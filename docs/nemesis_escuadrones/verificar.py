#!/usr/bin/env python3
"""Comprueba la cobertura de estados, variantes y bloqueos de los dos escuadrones."""

from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
import re
import sys

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'docs/campaign_evolution'))
from auditar import parse

MEMBERS = {'colonial': ('kestrel', 'patch', 'glass', 'match'),
           'cylon': ('vector', 'murmur', 'facet', 'ember')}
STATUS = ('dead', 'missing', 'recovering')
FLAG = re.compile(r'(bsg wing (colonial|cylon) (\w+)) (dead|missing|recovering)')


def child(node, *tokens):
    matches = node.children_named(*tokens)
    assert len(matches) == 1, (node.path, node.line, tokens)
    return matches[0]


def passes(node, states, *, any_term=False):
    checks = []
    for n in node.children:
        op = n.key
        if op in ('or', 'and'):
            checks.append(passes(n, states, any_term=(op == 'or')))
        else:
            assert op in ('has', 'not') and len(n.tokens) == 2, (n.path, n.line, n.tokens)
            checks.append((n.tokens[1] in states) == (op == 'has'))
    return any(checks) if any_term else all(checks)


def check_room(mission, squad, members):
    room = child(child(mission, 'on', 'offer'), 'conversation')
    paragraphs = [child(n, 'to', 'display') for n in room.children if n.key.startswith((
        'Peregrine ha vuelto al hangar.', 'La sala de espera esta iluminada.',
        'Mnemosyne ocupa la camara', 'La camara compartida esta abierta.'))]
    assert len(paragraphs) == 2
    for statuses in product((None, *STATUS), repeat=len(members)):
        state = {f'{squad} {name} {status}' for name, status in zip(members, statuses) if status}
        occupied = None in statuses
        assert passes(paragraphs[0], state) == occupied
        assert passes(paragraphs[1], state) != occupied


def check_variant(npc, spawn, prefix):
    gates = set(t.tokens for t in spawn.children)
    assert all(('not', f'{prefix} {status}') in gates for status in STATUS), npc.line
    assert len(npc.tokens) == 1, (npc.path, npc.line, npc.tokens)
    despawn = child(npc, 'to', 'despawn')
    assert f'{prefix} recovering' in despawn.children[0].tokens
    for trigger, status in (('destroy', 'dead'), ('capture', 'missing')):
        action = child(npc, 'on', trigger)
        assert action.children_named('set', f'{prefix} {status}')
        assert all(action.children_named('clear', f'{prefix} {ended}')
                   for ended in ('damaged','recovering','returned'))
    disable = child(npc, 'on', 'disable')
    assert disable.children_named('set', f'{prefix} recovering')
    assert disable.children_named('clear', f'{prefix} returned')
    event = child(disable, 'event')
    due = child(disable, f'{prefix} recovery due')
    assert due.tokens[1:] == ('=', 'days since epoch', '+', event.tokens[2])
    assert child(npc, 'on', 'assist').children_named('clear', f'{prefix} damaged')
    assert not child(npc, 'on', 'assist').children_named('clear', f'{prefix} recovering')
    return gates


def main():
    roots = list(parse(REPO, []))
    missions = {n.tokens[1]: n for n in roots if n.key == 'mission' and len(n.tokens) > 1}
    owners = defaultdict(set)
    appearances = Counter()
    for mission_id, mission in missions.items():
        variants = defaultdict(list)
        for n in mission.children_named('npc'):
            for spawn in n.children_named('to', 'spawn'):
                prefixes = {m[1] for s in spawn.children if len(s.tokens) == 2
                            if (m := FLAG.fullmatch(s.tokens[1])) and m[3] in MEMBERS[m[2]]}
                if not prefixes:
                    continue
                assert len(prefixes) == 1, (n.path, n.line)
                prefix = prefixes.pop()
                squad, name = prefix.rsplit(' ', 1)
                assigned = ('has', f'{squad} assigned')
                assert assigned in {t.tokens for t in spawn.children} or any(
                    assigned == t.tokens for g in mission.children_named('to', 'offer') for t in g.children)
                variants[prefix].append(check_variant(n, spawn, prefix))
                appearances[name] += 1
        for prefix, gates in variants.items():
            for old, new in combinations(gates, 2):
                assert any(({'has': 'not', 'not': 'has'}[op], flag) in new for op, flag in old), (
                    mission.path, mission_id, prefix)
        nodes = list(mission.walk())
        for side in MEMBERS:
            lock = f'bsg wing {side} deployed'
            if not any(n.tokens == ('set', lock) for n in nodes):
                continue
            owners[side].add(mission_id)
            assert child(mission, 'to', 'offer').children_named('not', lock)
            for ending in ('complete', 'fail'):
                assert any(n.tokens == ('clear', lock) for n in child(mission, 'on', ending).walk())
            if mission.children_named('on', 'abort'):
                assert any(n.tokens == ('clear', lock) for n in child(mission, 'on', 'abort').walk())

    for side, members in MEMBERS.items():
        name = side.capitalize()
        squad = f'bsg wing {side}'
        reconciliation = child(missions[f'BSG {name} Wing Deployment Reconcile'], 'to', 'offer')
        active_missions = {n.tokens[1].removesuffix(': active') for n in reconciliation.children
                           if n.key == 'not' and n.tokens[1].endswith(': active')}
        assert active_missions == owners[side], (side, active_missions ^ owners[side])
        print(f'{name}: {len(owners[side])} misiones con despliegue')
        check_room(missions[f'BSG {name} Wing Ready Room'], squad, members)
        lost_routes = [missions[f'BSG {name} Lost Routes {number}'] for number in range(18, 21)]
        state = f'bsg nemesis {side}'
        for route, days in zip(lost_routes, (3, 5)):
            assert child(child(route, 'on', 'complete'), f'{state} next day').tokens[1:] == (
                '=', 'days since epoch', '+', str(days))
        assert child(lost_routes[1], 'to', 'complete').children_named('has', f'{state} second lost')
        for ending in ('abort', 'fail'):
            assert child(lost_routes[2], 'on', ending).children_named('clear', f'{state} truce')

    print(f'{sum(appearances.values())} variantes protegidas')
    for name, count in sorted(appearances.items()):
        print(f'{name}: {count}')
    print('256 estados de la sala por facción comprobados.')


if __name__ == '__main__':
    main()
