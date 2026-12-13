#!/usr/bin/env python3
"""Escenarios de Endless Sky para Némesis y los escuadrones, con perfiles temporales."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import importlib.util
import os
import re
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
FRONTIER = HERE.parent / 'beyond_the_frontier/probar_motor.py'
spec = importlib.util.spec_from_file_location('frontera_motor', FRONTIER)
frontier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(frontier)

step, key, check = frontier.step, frontier.key, frontier.test
jump, choose, await_flag = frontier.jump, frontier.choice, frontier.await_flag
HQ = {'Colonial': ('Caprica (BSG)', 'Caprica (BSG)'), 'Cylon': ('Sector Cylon', 'Cylon Bastion')}
MEMBERS = {'Colonial': ('kestrel', 'patch', 'glass', 'match'), 'Cylon': ('vector', 'murmur', 'facet', 'ember')}


def npc_recovery(prefix, event, days):
    return [f'set "{prefix} recovering"', f'set "{prefix} damaged"',
            f'clear "{prefix} returned"', f'"{prefix} recovery due" = "days since epoch" + {days}',
            f'event "{event}" {days}']


def fixture(name, place, condition, actions, *, location='landing'):
    body = '\n'.join(f'\t\t{action}' for action in actions)
    if location == 'entering':
        source = f'\tsource\n\t\tsystem "{place}"\n\tdestination "{place} Anchorage"'
    else:
        source = f'\tsource "{place}"'
    return f'''
mission "A NM fixture {name}"
\t{location}
\tnon-blocking
\tinvisible
{source}
\tto offer
\t\t{condition}
\ton accept
{body}
'''


def pilot(case, system, planet, conditions, sequence):
    result = frontier.pilot(case, system, planet, conditions, sequence)
    return result.replace(f'test "Frontier {case}"', f'test "NM {case}"').replace(
        f'FRONTIER_OK_{case}', f'NM_OK_{case}')


def nemesis_case(case, side, number, *, second=False, previous_loss=False, retry=False, future=False, cancelled=False):
    prefix = f'bsg nemesis {side.lower()}'
    origin_system, origin = HQ[side]
    mission = f'BSG {side} Lost Routes {number}'
    setup = [f'"reputation: BSG {side}" = 40', f'set "BSG {side} Lost Routes {number - 1}: done"']
    if previous_loss or (retry and number == 18):
        setup.append(f'set "{prefix} first lost"')
    if retry and number == 19:
        setup.append(f'set "{prefix} second lost"')
    if future:
        setup.append(f'"{prefix} next day" = "days since epoch" + 3')
    if cancelled:
        sequence = choose() + depart()
        sequence += key('m') + key('i')
        sequence += check(f'has "{mission}: active"', f'has "{prefix} truce"')
        # Selecciona la mision activa y confirma el aborto en el mapa.
        sequence += key('Right') + '\t\tinput\n\t\t\tkey a\n\t\t\t\tshift\n' + key('Return') + check(f'not "{mission}: active"',
                                                     f'has "{mission}: aborted"', f'not "{prefix} truce"')
    elif future:
        sequence = key('Return') * 5 + check(f'not "{mission}: active"', f'not "{mission}: offered"')
    else:
        sequence = choose(second=second)
        sequence += check(f'has "{mission}: active"')
        if number in (18, 20):
            flag = 'challenge' if number == 18 else 'truce'
            sequence += check(f'{"not" if second else "has"} "{prefix} {flag}"')
        sequence += depart()
    return pilot(case, origin_system, origin, setup, sequence)


def depart():
    return key('d') + step('label departure') + step('branch departure', 'has "flagship landed"')


def recovery_case(case, side, *, legacy=False):
    member = MEMBERS[side]
    group = f'bsg wing {side.lower()}'
    prefix = [f'{group} {name}' for name in member]
    event = [f'BSG {side} Wing {name} Recovery' for name in member]
    conditions = ['set "nm recovery scenario"', '"reputation: BSG Cylon" = 40']
    if legacy:
        conditions.extend((f'set "{prefix[0]} recovering"', f'set "{prefix[0]} damaged"'))
    actions = [f'event "{event[0]}" 1'] if legacy else npc_recovery(prefix[0], event[0], 1)
    for i, terminal in enumerate(('dead', 'missing'), start=1):
        actions += npc_recovery(prefix[i], event[i], 1) + [
            f'set "{prefix[i]} {terminal}"', f'clear "{prefix[i]} recovering"',
            f'clear "{prefix[i]} damaged"', f'clear "{prefix[i]} returned"']
    actions += npc_recovery(prefix[3], event[3], 1)
    actions += [f'"{prefix[3]} recovery due" = "days since epoch" + 3']
    actions += [f'clear "{prefix[0]} damaged"', 'set "nm first recovery scheduled"']

    sequence = check('has "nm first recovery scheduled"', f'has "{prefix[0]} recovering"',
                     f'not "{prefix[0]} damaged"', f'not "{prefix[0]} returned"')
    sequence += key('d') + jump('Foundry Road', 'first_day')
    sequence += check(f'not "{prefix[0]} recovering"', f'has "{prefix[0]} returned"',
                      f'has "{prefix[1]} dead"', f'not "{prefix[1]} returned"',
                      f'has "{prefix[2]} missing"', f'not "{prefix[2]} dead"', f'not "{prefix[2]} returned"',
                      f'has "{prefix[3]} recovering"', f'not "{prefix[3]} returned"')
    sequence += await_flag('nm deferred recovery scheduled', 'deferred_event')
    sequence += step('apply', 'set "nm repeat recovery"') + jump('Ferrum Relay', 'second_day')
    sequence += await_flag('nm repeat scheduled', 'repeat_event')
    sequence += check(f'not "{prefix[0]} returned"', f'has "{prefix[0]} recovering"')
    sequence += jump('Foundry Road', 'third_day')
    sequence += check(f'has "{prefix[0]} returned"', f'not "{prefix[0]} recovering"')
    sequence += step('apply', 'set "nm third recovery"') + jump('Ferrum Relay', 'fourth_day')
    sequence += await_flag('nm third scheduled', 'third_event')
    sequence += check(f'not "{prefix[0]} returned"', f'has "{prefix[0]} recovering"')
    sequence += jump('Foundry Road', 'fifth_day')
    sequence += check(f'has "{prefix[0]} returned"', f'not "{prefix[0]} recovering"',
                      f'has "{prefix[3]} returned"', f'not "{prefix[3]} recovering"')

    data = pilot(case, 'Ferrum Relay', 'Ferrum Relay Anchorage', conditions, sequence)
    data += fixture('start recovery', 'Ferrum Relay Anchorage', 'has "nm recovery scenario"', actions)
    data += fixture('repeat recovery', 'Ferrum Relay', 'has "nm repeat recovery"',
                    npc_recovery(prefix[0], event[0], 1) + ['set "nm repeat scheduled"'], location='entering')
    data += fixture('third recovery', 'Ferrum Relay', 'has "nm third recovery"',
                    npc_recovery(prefix[0], event[0], 1) + ['set "nm third scheduled"'], location='entering')
    return data + fixture('pending recovery', 'Foundry Road', 'has "nm first recovery scheduled"',
                          [f'event "{event[3]}" 2', 'set "nm deferred recovery scheduled"'], location='entering')


def lock_case(case, side, *, owner=False):
    prefix = f'bsg wing {side.lower()}'
    mid = 'BSG Operaciones 02 Correo' if side == 'Colonial' else 'BSG Cylon 02 Sabotage'
    setup = [f'set "{prefix} deployed"']
    if owner:
        setup.append(f'set "{mid}: active"')
    seq = check(f'{"has" if owner else "not"} "{prefix} deployed"')
    return pilot(case, 'Ferrum Relay', 'Ferrum Relay Anchorage', setup, seq)


def cases():
    result = {}
    for side in HQ:
        faction = side.lower()
        stories = {
            'challenge': (18, {}), 'protect': (18, {'second': True}),
            'first_retry': (18, {'retry': True}), 'second_retry': (19, {'retry': True}),
            'second_survivor': (19, {}), 'second_loss': (19, {'previous_loss': True}),
            'delay_second': (19, {'future': True}), 'delay_final': (20, {'future': True}),
            'truce': (20, {}), 'duel': (20, {'second': True}), 'abort_truce': (20, {'cancelled': True}),
        }
        for title, (chapter, options) in stories.items():
            name = f'{faction}_{title}'
            result[name] = nemesis_case(name, side, chapter, **options)
        for title, options in (('legacy_recovery', {'legacy': True}), ('recovery', {})):
            name = f'{faction}_{title}'
            result[name] = recovery_case(name, side, **options)
        for title, options in (('lock_owned', {'owner': True}), ('lock_orphan', {})):
            name = f'{faction}_{title}'
            result[name] = lock_case(name, side, **options)
    return result


# ShipEvent::DESTROY en Endless Sky 0.11.4.
DESTROY = 1 << 7
TOKEN = re.compile(r'"([^"]*)"|`([^`]*)`|([^\s"`]+)')


def tokens(line):
    return tuple(next(value for value in match.groups() if value is not None)
                 for match in TOKEN.finditer(line))


def saved_opponents(cfg, case):
    side, label = case.split('_', 1)
    side = side.capitalize()
    if label in ('challenge', 'protect', 'first_retry'):
        number, expected = 18, {'Unregistered Freighter'}
        if label != 'first_retry':
            expected.add('Kestrel' if side == 'Colonial' else 'Captain Mara Venn')
    elif label in ('second_loss', 'second_survivor', 'second_retry'):
        number = 19
        base, alternate = (('Kestrel', 'Kestrel, Resurrected') if side == 'Colonial'
                           else ('Captain Mara Venn', 'Lieutenant Tamsin Roe'))
        expected = {'Flight Record Courier', 'Courier Hunter'}
        if label != 'second_retry':
            expected.add(alternate if label == 'second_loss' else base)
    else:
        number = 20
        expected = {'Relief Officer Line Ship'}
        if label == 'truce':
            expected.update(('Silencing Detail Lead', 'Silencing Detail Wingmate'))
    mission = f'BSG {side} Lost Routes {number}'
    for file in sorted((cfg / 'saves').glob('*.txt')):
        if '~' in file.name:
            continue
        active = False
        spawned = False
        enemies = set()
        required = set()
        for line in file.read_text().splitlines():
            node = tokens(line)
            if not node:
                continue
            indent = len(line) - len(line.lstrip())
            if indent == 0:
                active = node[:2] == ('mission', mission)
            elif active and indent == 1:
                spawned = node[0] == 'npc'
                must_kill = False
            elif active and indent == 2:
                if node == ('to', 'spawn'):
                    spawned = False
                if node[:1] == ('succeed',):
                    must_kill = int(node[1]) & DESTROY
            elif active and indent == 3 and spawned and node[0] == 'name':
                enemies.add(node[1])
                if must_kill:
                    required.add(node[1])
        kill = set() if label == 'protect' else expected - {
            'Unregistered Freighter', 'Flight Record Courier', 'Courier Hunter'}
        if label == 'truce':
            kill -= {'Relief Officer Line Ship'}
        if enemies == expected and required == kill:
            return True
    return False


def prepare_final_report(cfg, side):
    """Prepara objetivos resueltos en la copia de prueba, sin simular el combate."""
    path = cfg / 'saves/a b.txt'
    active = False
    npc = False
    needs_kill = False
    absent = False
    marked = 0
    result = []
    for line in path.read_text().splitlines(keepends=True):
        node = tokens(line)
        if node:
            indent = len(line) - len(line.lstrip())
            if indent == 0:
                active = node[:2] == ('mission', f'BSG {side.capitalize()} Lost Routes 20')
            elif active and indent == 1:
                npc = node[0] == 'npc'
                needs_kill = False
                absent = False
                if node == ('waypoint', 'Ragnar Belt'):
                    continue
            elif active and npc and indent == 2:
                if node[0] == 'succeed':
                    needs_kill = bool(int(node[1]) & DESTROY)
                elif node == ('to', 'spawn'):
                    absent = True
                elif node[0] == 'ship' and needs_kill and not absent:
                    result.extend((line, f'\t\t\tactions {DESTROY}\n'))
                    marked += 1
                    continue
        result.append(line)
    assert marked > 0, 'Objetivos de Ragnar no encontrados en el guardado de prueba'
    path.write_text(''.join(result))


def launch(cmd, env, log, name, *, mode='w'):
    with log.open(mode) as stream:
        try:
            run_result = subprocess.run([*cmd, name], env=env, stdout=stream, stderr=subprocess.STDOUT,
                                        timeout=100, check=False)
        except subprocess.TimeoutExpired:
            print(f'{name} TIMEOUT', flush=True)
            return False
    return run_result.returncode == 0


def run(case, data, args):
    with TemporaryDirectory(prefix='cyrannus-nemesis-') as temp:
        cfg = Path(temp)
        fixture_data = cfg / 'plugins/zzz_NemesisFixture/data'
        fixture_data.mkdir(parents=True)
        (cfg / 'plugins/Battlestar-Cyrannus').symlink_to(args.repo)
        (fixture_data / 'fixture.txt').write_text(data, encoding='ascii')
        help_nodes = (args.resources / 'data/_ui/help.txt').read_text().splitlines()
        (cfg / 'preferences.txt').write_text(''.join(f'"help: {node.split(chr(34))[1]}" 1\n'
                                                    for node in help_nodes if node.startswith('help "')))
        local_libs = str(args.resources / 'usr/lib')
        inherited_libs = os.environ.get('LD_LIBRARY_PATH')
        env = {**os.environ, 'SDL_VIDEODRIVER': 'offscreen', 'ALSOFT_DRIVERS': 'null',
               'LIBGL_ALWAYS_SOFTWARE': '1', 'LD_LIBRARY_PATH': f'{local_libs}:{inherited_libs}' if inherited_libs else local_libs}
        log = args.out / f'{case}.log'
        cmd = [args.engine, '-r', args.resources, '-c', cfg, '--rng-seed', '362', '--test']
        passed = launch(cmd, env, log, f'NM {case}') and f'NM_OK_{case}' in log.read_text()
        side, label = case.split('_', 1)
        if passed and label in ('challenge', 'protect', 'first_retry', 'second_retry',
                                'second_loss', 'second_survivor', 'truce', 'duel'):
            passed = saved_opponents(cfg, case)
            with log.open('a') as stream:
                stream.write(f'NPC y objetivos activos verificados en el guardado: {passed}\n')
        if passed and label == 'truce':
            continuation = ('test "NM reload"\n\tstatus active\n\tsequence\n' + key('l') + key('l')
                            + check(f'has "BSG {side.capitalize()} Lost Routes 20: active"',
                                    f'has "bsg nemesis {side} truce"', f'not "bsg nemesis {side} closed"')
                            + step('debug "NM_RELOAD_OK"'))
            (fixture_data / 'reload.txt').write_text(continuation, encoding='ascii')
            passed = launch(cmd, env, log, 'NM reload', mode='a') and 'NM_RELOAD_OK' in log.read_text()
        if passed and label in ('truce', 'duel'):
            prepare_final_report(cfg, side)
            mission = f'BSG {side.capitalize()} Lost Routes 20'
            truce = 'has' if label == 'truce' else 'not'
            planet = HQ[side.capitalize()][1]
            redock = depart() + frontier.land(planet, 'report_port')
            completion = ('test "NM closure"\n\tstatus active\n\tsequence\n' + key('l') + key('l')
                          + step('branch "reported"', f'has "{mission}: done"')
                          + redock + step('label "reported"')
                          + await_flag(f'{mission}: done', 'resolved')
                          + check(f'has "bsg nemesis {side} closed"', f'{truce} "bsg nemesis {side} truce"')
                          + step('debug "NM_CLOSURE_OK"'))
            (fixture_data / 'closure.txt').write_text(completion, encoding='ascii')
            passed = launch(cmd, env, log, 'NM closure', mode='a') and 'NM_CLOSURE_OK' in log.read_text()
        print(f'{case} {"OK" if passed else "FAIL"}', flush=True)
        return passed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('engine', type=lambda p: Path(p).absolute())
    parser.add_argument('resources', type=lambda p: Path(p).resolve())
    parser.add_argument('--repo', type=lambda p: Path(p).resolve(), default=HERE.parents[1])
    parser.add_argument('--out', type=Path, required=True)
    scenarios = cases()
    parser.add_argument('--case', choices=scenarios, action='append')
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    names = args.case or list(scenarios)
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        passed = list(pool.map(lambda name: run(name, scenarios[name], args), names))
    return 0 if all(passed) else 1


if __name__ == '__main__':
    raise SystemExit(main())
