#!/usr/bin/env python3
"""Valida y vuelve a inventariar las tramas incorporadas y las rivalidades recuperadas."""

import argparse
from collections import Counter, defaultdict, deque
import csv
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'campaign_evolution'))
from auditar import parse


STORIES = {
    'Colonial': {
        'La deuda de Tauron': ('Tauron Origin', 'Tauron Pursuit', 'Tauron Renewal', 'Tauron Settlement'),
        'El convoy que nunca llego': ('Convoy Trace', 'Convoy Witness'),
        'Ecos de la Primera Guerra': ('Echoes Survey', 'Echoes Deposit'),
        'Dos turnos de aire': ('Dawn Pressure', 'Dawn Return'),
    },
    'Cylon': {
        'El cazador de ecos': ('Echo Origin', 'Echo Pursuit', 'Echo Renewal', 'Echo Settlement'),
        'El nodo silencioso': ('Node Field', 'Node Review'),
        'Fragmentos de identidad': ('Fragments Read', 'Fragments Route'),
        'La escoria que vuelve': ('Heat Observe', 'Heat Refit'),
    },
    'Compartida': {
        'El corredor sin firma (perspectiva colonial)': ('Lantern Colonial Rescue', 'Lantern Colonial Witnesses'),
        'El corredor sin firma (perspectiva cylon)': ('Lantern Cylon Verify', 'Lantern Cylon Key'),
    },
    'Hallazgo': {
        'Las flechas de la helada': ('Discovery Frost',),
        'La marca de retorno': ('Discovery Chalk',),
        'Bajo la pista de Coldwell': ('Discovery Silence',),
        'Tres golpes de taller': ('Discovery Shard',),
        'Una luz entre dos turnos': ('Discovery Lantern Relay',),
        'El eco entre dos compases': ('Discovery Dark',),
    },
}


def index(records, key):
    return {n.tokens[1]: n for n in records if n.key == key and len(n.tokens) > 1}


def first(node, key):
    return next((child.tokens[1] for child in node.children_named(key) if len(child.tokens) > 1), '')


def records(root):
    issues = []
    result = list(parse(root, issues))
    assert not [issue for issue in issues if issue[0] == 'error'], issues
    return result


def csv_output(path, columns, rows):
    with path.open('w', encoding='utf-8', newline='') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(columns)
        writer.writerows(rows)


def distances(graph, source):
    found = {source: 0}
    queue = deque([source])
    while queue:
        current = queue.popleft()
        for neighbor in sorted(graph[current]):
            if neighbor not in found:
                found[neighbor] = found[current] + 1
                queue.append(neighbor)
    return found


def geography(nodes):
    graph, objects = defaultdict(set), {}
    for system in (n for n in nodes if n.key == 'system' and len(n.tokens) > 1):
        name = system.tokens[1]
        graph[name]
        for child in system.children:
            if child.key == 'link' and len(child.tokens) > 1:
                other = child.tokens[1]
                graph[name].add(other)
                graph[other].add(name)
        for child in system.walk():
            if child.key == 'object' and len(child.tokens) > 1:
                objects[child.tokens[1]] = name
    return graph, objects


def route(origin, checkpoints, destination, graph):
    if not origin:
        return None
    if not destination:
        destination = origin
    sequence = [origin, *checkpoints, destination]
    segments = [distances(graph, place).get(target) for place, target in zip(sequence, sequence[1:])]
    assert None not in segments, sequence
    return sum(segments)


def check_dependencies(edges):
    dependencies = defaultdict(set)
    for mission, required, _ in edges:
        dependencies[mission].add(required)
    visited, visiting = set(), set()

    def visit(mission):
        assert mission not in visiting, f'Dependencia circular en {mission}'
        if mission not in visited:
            visiting.add(mission)
            for required in dependencies[mission]:
                visit(required)
            visiting.remove(mission)
            visited.add(mission)

    for mission in list(dependencies):
        visit(mission)


def inventory(nodes, before, out):
    all_missions = index(nodes, 'mission')
    base = index(before, 'mission')
    new = {key: node for key, node in all_missions.items() if key.startswith('BF ')}
    expected = {'BF ' + entry for groups in STORIES.values() for stages in groups.values() for entry in stages}
    assert set(new) == expected == all_missions.keys() - base.keys()
    assert base.keys() <= all_missions.keys()
    assert sum(n.key == 'mission' for n in nodes) == len(all_missions)
    graph, places = geography(nodes)
    old_graph, old_places = geography(before)
    assert graph == old_graph and places == old_places
    base_sources = Counter(places.get(first(m, 'source')) for m in base.values())
    here = defaultdict(set)
    table, deps = [], []
    for side, groups in STORIES.items():
        for title, stages in groups.items():
            for entry in stages:
                key = 'BF ' + entry
                m = new[key]
                source = first(m, 'source')
                if source:
                    source_systems = [places[source]]
                else:
                    source_node = m.children_named('source')[0]
                    source_systems = list(source_node.children_named('system')[0].tokens[1:])
                dest = first(m, 'destination') or source
                dest_system = places[dest]
                waypoints = [n.tokens[1] for n in m.children_named('waypoint')]
                stops = [places[n.tokens[1]] for n in m.children_named('stopover')]
                npc_sites = [first(n, 'system') for n in m.children_named('npc') if first(n, 'system')]
                checks = list(dict.fromkeys([*stops, *waypoints, *npc_sites]))
                hops = [route(src, checks, dest_system, graph) for src in source_systems]
                modes = [n.key for n in m.children if n.key in {'cargo', 'passengers', 'waypoint', 'stopover'}]
                modes.extend(' '.join(n.tokens[1:]) or 'contacto' for n in m.children_named('npc'))
                for place in set(source_systems + [dest_system] + checks):
                    here[place].add(key)
                payment = sum(int(n.tokens[1]) for n in m.walk() if n.key == 'payment')
                table.append((side, title, key, first(m, 'name'), source or ' | '.join(source_systems), dest,
                              ' | '.join(checks), min(hops), max(hops), ' | '.join(modes), payment))
                for n in m.walk():
                    if n.key == 'has' and n.tokens[1].endswith(': done'):
                        ref = n.tokens[1][:-6]
                        assert ref in all_missions and ref != key, (key, ref)
                        deps.append((key, ref, 'finalizada'))
                if entry.endswith(('Pursuit', 'Renewal')):
                    assert dest_system not in source_systems, (entry, dest_system)
    csv_output(out / 'inventario_tramas.csv', ('perspectiva','trama','id','titulo','origen','destino','escalas',
                                               'saltos_min','saltos_max','objetivos','creditos'), table)
    for side in ('Colonial', 'Cylon'):
        for stage in (19, 20):
            deps.append((f'BSG {side} Lost Routes {stage}', f'BSG {side} Lost Routes {stage - 1}',
                         'finalizada y fecha de seguimiento'))
    check_dependencies(deps)
    for key, mission in sorted(new.items()):
        for condition in mission.children_named('to', 'offer') + mission.children_named('to', 'accept'):
            for node in condition.children:
                if node.key in {'has', 'not'} and len(node.tokens) > 1 and node.tokens[1].startswith('bf '):
                    deps.append((key, node.tokens[1], f'{condition.tokens[1]} {node.key}'))
                if node.key == 'days since epoch':
                    deps.append((key, node.tokens[2], 'fecha mínima'))
    csv_output(out / 'dependencias_misiones.csv', ('mision','dependencia','condicion'), deps)
    csv_output(out / 'distribucion_geografica.csv', ('sistema','ofertas_fijas_antes','misiones_nuevas_que_lo_usan','misiones'),
               ((sys_name, base_sources[sys_name], len(entries), ' | '.join(sorted(entries)))
                for sys_name, entries in sorted(here.items())))

    provinces = {'BF Tauron': 'tauron', 'BF Echo': 'eco'}
    for prefix, state in provinces.items():
        for stage in ('Pursuit', 'Renewal'):
            visit = new[f'{prefix} {stage}']
            tokens = {node.tokens for node in visit.walk()}
            assert ('not', f'bf {state} closed') in tokens
            assert ('days since epoch', '>=', f'bf {state} next') in tokens
            assert ('set', f'bf {state} closed') in tokens
            assert not visit.children_named('repeat')
        endings = new[f'{prefix} Settlement']
        assert any(n.tokens == ('set', f'bf {state} closed') for n in endings.walk())
    news = index(nodes, 'news')
    baseline_news = index(before, 'news')
    new_news = {key: n for key, n in news.items() if key.startswith('BF ')}
    states = {n.tokens[1] for m in new.values() for n in m.walk() if n.key == 'set' and len(n.tokens) > 1}
    for rule in new_news.values():
        assert rule.children_named('location') and rule.children_named('to', 'show')
        for n in rule.walk():
            if n.key == 'planet':
                assert set(n.tokens[1:]) <= places.keys()
            if n.key in {'has', 'not'} and n.tokens[1].startswith('bf '):
                assert n.tokens[1] in states, n.tokens

    csv_output(out / 'comparacion_antes_despues.csv', ('indicador','antes','despues','criterio'), (
        ('Misiones definidas', len(base), len(all_missions), 'IDs unicos'),
        ('Noticias definidas', len(baseline_news), len(news), 'IDs unicos'),
        ('Rivalidades identificadas', 2, 4, 'Dos recuperadas y dos nuevas'),
        ('Cadenas coloniales nuevas', 0, len(STORIES['Colonial']), 'Incluye Tauron'),
        ('Cadenas cylon nuevas', 0, len(STORIES['Cylon']), 'Incluye Eco'),
        ('Tramas compartidas nuevas', 0, 1, 'Dos perspectivas'),
        ('Hallazgos independientes nuevos', 0, len(STORIES['Hallazgo']), 'Excluye los B31 anteriores'),
        ('Sistemas con contenido de la expansion', 0, len(here), 'Origen, destino u objetivo'),
        ('Planetas asociados', len(old_places), len(places), 'Objetos con ID en los sistemas'),
        ('Misiones que conceden licencias nuevas', 0, 0, 'Sin cambios en la carrera militar'),
    ))
    print(f'{len(new)} misiones, {len(new_news)} noticias, {len(here)} sistemas, {len(deps)} dependencias registradas')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--base', required=True, type=Path)
    cli.add_argument('--repo', default=Path(__file__).resolve().parents[2], type=Path)
    cli.add_argument('--out', default=Path(__file__).resolve().parent, type=Path)
    args = cli.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for path in (args.repo / 'data').glob('frontier_*.txt'):
        assert path.read_bytes().isascii(), path
    inventory(records(args.repo), records(args.base), args.out)


if __name__ == '__main__':
    main()
