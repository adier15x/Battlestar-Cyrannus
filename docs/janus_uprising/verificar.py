#!/usr/bin/env python3
"""Comprueba las interfaces y el inventario del arco de Jano."""
import argparse
from collections import Counter, defaultdict, deque
import csv
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'campaign_evolution'))
from auditar import parse


def root_index(roots, kind):
    return {n.tokens[1]: n for n in roots if n.key == kind and len(n.tokens) > 1}


def first(node, key):
    return next((c.tokens[1] for c in node.children_named(key) if len(c.tokens) > 1), '')


def parse_root(root):
    problems = []
    records = list(parse(root, problems))
    assert not [row for row in problems if row[0] == 'error'], root
    return records


def write(path, headers, rows):
    with path.open('w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(headers)
        writer.writerows(rows)


def map_index(roots):
    edges, planets = defaultdict(set), {}
    for n in roots:
        if n.key != 'system' or len(n.tokens) < 2:
            continue
        name = n.tokens[1]
        for child in n.walk():
            if len(child.tokens) < 2:
                continue
            if child.key == 'object':
                planets[child.tokens[1]] = name
            if child.key == 'link':
                other = child.tokens[1]
                edges[name].add(other)
                edges[other].add(name)
    return edges, planets


def reachable(edges, source, dest):
    queue = deque([source])
    visited = {source}
    while queue:
        place = queue.popleft()
        if place == dest:
            return True
        for neighbor in edges.get(place, ()):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
    return False


def check_dag(nodes, dependencies):
    edges = defaultdict(set)
    for name, dependency, _, kind in dependencies:
        if kind == 'mision':
            edges[name].add(dependency)
    visiting, visited = set(), set()

    def visit(item):
        assert item not in visiting, f'Ciclo en {item}'
        if item not in visited:
            visiting.add(item)
            for required in edges[item]:
                visit(required)
            visiting.remove(item)
            visited.add(item)

    for item in nodes:
        visit(item)


def validate(before, after, out):
    missions = root_index(after, 'mission')
    old = root_index(before, 'mission')
    new = {key: n for key, n in missions.items() if key.startswith('BSG JU ')}
    assert old.keys() <= missions.keys()
    assert missions.keys() - old.keys() == new.keys()
    assert sum(n.key == 'mission' for n in after) == len(missions)
    events = root_index(after, 'event')
    ju_events = {name: n for name, n in events.items() if name.startswith('BSG JU ')}
    graphs, planets = map_index(after)
    assert (graphs, planets) == map_index(before)
    outfits, ships = root_index(after, 'outfit'), {}
    for n in after:
        if n.key == 'ship':
            key = n.tokens[-1]
            ships.setdefault(key, n)
    prerequisites, table = [], []
    for name, n in new.items():
        start, end = first(n, 'source'), first(n, 'destination')
        stops = [c.tokens[1] for c in n.children_named('stopover')]
        objectives = [' / '.join(c.tokens[1:]) for c in n.children_named('npc') if len(c.tokens) > 1]
        nodes = [planets[start], *(planets[p] for p in stops), planets[end]]
        assert all(reachable(graphs, a, b) for a, b in zip(nodes, nodes[1:])), name
        controls = []
        for c in n.children_named('to', 'offer') + n.children_named('to', 'accept'):
            for term in c.walk():
                if term.key not in {'has', 'not'} or len(term.tokens) < 2:
                    continue
                tag = term.tokens[1]
                kind = 'condicion'
                dep = tag
                if term.key == 'has' and tag.endswith(': done'):
                    dep, kind = tag[:-6], 'mision'
                    assert dep in missions and dep != name, (name, dep)
                if term.key == 'has' and tag.startswith('bsg start '):
                    controls.append(tag)
                prerequisites.append((name, dep, term.key, kind))
        assert len(controls) == 1, name
        consequences = [c.tokens[1] for c in n.walk() if c.key == 'event']
        assert set(consequences) <= ju_events.keys()
        for npc in n.children_named('npc'):
            for child in npc.children_named('ship'):
                assert child.tokens[1] in ships, child.tokens
        table.append((name, first(n,'name'), controls[0].split()[-1], start, end, ' | '.join(stops),
                      ' | '.join(objectives), ' | '.join(consequences)))
    check_dag(new, prerequisites)
    write(out / 'inventario_misiones.csv',
          ('mision','titulo','perspectiva','origen','destino','escalas','objetivos_npc','eventos'), table)
    write(out / 'dependencias_narrativas.csv', ('mision','depende_de','operador','tipo'), prerequisites)

    fleets = {name: n for name, n in root_index(after, 'fleet').items() if name.startswith('BSG JU ')}
    variants = []
    for name, n in fleets.items():
        if first(n,'government') != 'BSG Janus Directorate':
            continue
        for variant in n.children_named('variant'):
            hulls = []
            for ship in variant.children:
                model = ships[ship.key]
                hulls.append(model.tokens[1])
            assert any(hull.startswith('Colonial') or hull.startswith('BSG Fleet') for hull in hulls), name
            assert any(hull.startswith('Cylon') or hull.startswith('BSG Cylon') for hull in hulls), name
            variants.append((name, variant.tokens[1], ' | '.join(' x'.join(c.tokens) for c in variant.children)))
    write(out / 'inventario_flotas_mixtas.csv', ('flota','peso','naves'), variants)
    assert len(variants) == 10
    refit = ships['BSG JU Spectre Refit']
    catalog = index_outfits(refit)
    assert 'BSG Colonial DRADIS Pasivo' in catalog and 'BSG Cylon DRADIS Integrado' not in catalog
    assert len([k for k,v in outfits.items() if v.path.endswith('electronic_warfare02.txt')]) == 16
    for key in ('bsg computer capacity','bsg ew sensor channel','mass','outfit space'):
        def attr(outfit):
            return first(outfits[outfit],key)
        assert attr('BSG Colonial DRADIS Pasivo') == attr('BSG Cylon DRADIS Integrado'), key
    assert not first(outfits['BSG Colonial DRADIS Pasivo'],'energy consumption')

    territory = defaultdict(set)
    changes = []
    for name, event in ju_events.items():
        effects = [c.tokens[1] for c in event.children_named('set') + event.children_named('clear')]
        systems = [c.tokens[1] for c in event.children_named('system')]
        for place in systems:
            territory[place].add(name)
        changes.append((name,' | '.join(effects),' | '.join(systems),
                        ' | '.join(c.tokens[1] for c in event.children_named('planet'))))
    assert set(territory) == {'Sable Mill','Cold Crucible','Vigil Narrows','Foundry Road'}
    assert not any(c.key=='date' for event in ju_events.values() for c in event.children)
    for side in ('Colonial','Cylon'):
        bridge = missions[f'BSG {side} Three Lights Save Bridge']
        assert any(c.tokens == ('has','bsg janus collapsed') for c in bridge.walk())
        first_prelude = missions[f'BSG {side} Undertow Prelude 1']
        assert any(c.tokens == ('has','bsg janus collapsed') for c in first_prelude.walk())
        front = missions[f'BSG {side} Changing Front 5']
        assert not any(c.tokens[:2] == ('event',f'BSG {side} Three Lights Distress') for c in front.walk())
    assert not any('undertow' in token.lower() for e in ju_events.values() for c in e.walk() for token in c.tokens)
    write(out / 'eventos_persistentes.csv', ('evento','marcas','sistemas','planetas'), changes)
    write(out / 'sistemas_afectados.csv', ('sistema','eventos'),
          ((name,' | '.join(sorted(xs))) for name,xs in sorted(territory.items())))
    old_counts = Counter(n.key for n in before)
    final_counts = Counter(n.key for n in after)
    write(out / 'comparacion_antes_despues.csv', ('indicador','antes','despues'),
          [(key,old_counts[key],final_counts[key]) for key in ('mission','news','event','fleet','ship','government','system','planet')]
          + [('sistemas afectados por la rebelion publica',0,len(territory)),('composiciones mixtas de Jano',0,len(variants))])
    print(f'{len(new)} misiones, {len(ju_events)} eventos, {len(territory)} sistemas, {len(variants)} composiciones mixtas')


def index_outfits(model):
    return {child.key for outfit in model.children_named('outfits') for child in outfit.children}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--base', required=True, type=Path)
    cli.add_argument('--repo', default=Path(__file__).resolve().parents[2], type=Path)
    cli.add_argument('--out', default=Path(__file__).resolve().parent, type=Path)
    args = cli.parse_args()
    for p in (args.repo / 'data').glob('janus_uprising_*.txt'):
        assert p.read_bytes().isascii(), p.name
    args.out.mkdir(parents=True, exist_ok=True)
    validate(parse_root(args.base), parse_root(args.repo), args.out)


if __name__ == '__main__':
    main()
