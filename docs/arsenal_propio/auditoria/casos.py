"""Matriz de puertos reales y armas de prueba."""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
FIXED = (
    ('Fang Light Autocannon', 'Colonial Raptor'),
    ('Gouger Industrial Light Autocannon', 'Cylon War Raider'),
    ('Colonial HD-70 Lightning Launcher (Shield)', 'Colonial Raptor'),
    ('Cylon Type B Bereaver Launcher (Hull)', 'Cylon Heavy Raider'),
    ('Colonial HD-X40(M) Deluge Tube (Shield)', 'Colonial Minerva'),
    ('Cylon Saturation XL Tube (Hull)', 'Cylon Argos'),
    ('Saber-P Medium Cannon Battery', 'Colonial Maul'),
    ('Eradicator-P Heavy Cannon Battery', 'Cylon Jormung'),
    ('BSG Colonial Proyector de Impulsos', 'Colonial Rhino'),
    ('BSG Cylon Emisor de Fase', 'Cylon Marauder'),
)


def cases(repo):
    jobs = json.loads((repo/'docs/arsenal_propio/recursos.json').read_text())
    result = []
    for job in jobs.values():
        if job['method'] != 'mount':
            continue
        kind, faction, name = (job[k] for k in ('kind', 'faction', 'id'))
        if kind == 'missile':
            hull = 'Colonial Battlestar' if faction == 'Colonial' else 'Cylon Basestar'
        elif kind == 'mining' or kind == 'tractor':
            hull = 'BSG Colonial Ore Miner' if faction != 'Cylon' else 'BSG Prospecting Skiff'
        elif 'Mole Industrial' in name or 'Gutter Industrial' in name:
            hull = 'Colonial Miner'
        elif 'R4Dual' in name or (kind == 'ballistic' and job['heavy'] and faction != 'Cylon'):
            hull = 'Colonial Jotunn'
        elif faction == 'Cylon':
            hull = 'Cylon Jormung' if job['heavy'] else 'Cylon Wraith'
        else:
            hull = 'Colonial Maul'
        result.append((hull, name, kind))
        if kind == 'missile':
            other = '(Shield)' if name.endswith('(Hull)') else '(Hull)'
            result.append((hull, name.rsplit(' ', 1)[0]+' '+other, kind))
    return result + [(ship, gear, 'variante') for gear, ship in FIXED]


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', type=Path, default=REPO)
    a = p.parse_args()
    for i, row in enumerate(cases(a.repo), 1):
        print(f'P{i:02d}', *row, sep='\t')
