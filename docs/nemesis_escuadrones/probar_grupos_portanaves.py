#!/usr/bin/env python3
"""Prueba las escoltas de la Vigilant y la Axiom en las misiones originales."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import importlib.util
import os
from pathlib import Path
import re
import shlex
import subprocess

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('janus', HERE.parent / 'janus_uprising/probar_motor.py')
janus = importlib.util.module_from_spec(spec)
spec.loader.exec_module(janus)

BASES = {'Colonial': ('Picon (BSG)', 'Picon Orbital Yards'),
         'Cylon': ('Sector Cylon', 'Bastion Service Array')}
SHIPS = {'Colonial': ('Vigilant', 'Baluarte de la Vigilant', 'Guardia de la Vigilant', 'Peregrine'),
         'Cylon': ('Axiom', 'Vigilia de Axiom', 'Custodia de Axiom', 'Mnemosyne')}
RESCUE = {'Colonial': 'Camilla de Peregrine', 'Cylon': 'Enlace de rescate Mnemosyne'}
CASES = {
    'enlace_colonial': ('Colonial', 2, 'Colonial Viper (Advanced)', ('Corredor de Cyrannus', 'Tylium Steps'), 'Tylium Steps Anchorage'),
    'enlace_cylon': ('Cylon', 2, 'Cylon Raider (Advanced)', ('Ferrum Relay',), 'Ferrum Relay Anchorage'),
    'rescate_colonial': ('Colonial', 4, 'Colonial Viper Mk VII', ('Estrecho de Virgon',), 'Virgon Transit Hub'),
    'rescate_cylon': ('Cylon', 4, 'Cylon War Raider', ('Ferrum Relay', 'Red Silo'), 'Red Silo Anchorage'),
    'convoy_colonial': ('Colonial', 7, 'Colonial Viper Mk VII', ('Caprica (BSG)', 'Sagittaron (BSG)', 'Paso de Tauron'), 'Tauron Ore Exchange'),
    'convoy_cylon': ('Cylon', 7, 'Cylon War Raider', ('Ferrum Relay', 'Foundry Road'), 'Foundry Road Anchorage'),
    'evaluacion_colonial': ('Colonial', 8, 'Colonial Viper Mk VII', ('Caprica (BSG)', 'Sagittaron (BSG)', 'Paso de Tauron'), 'Tauron Ore Exchange'),
    'evaluacion_cylon': ('Cylon', 8, 'Cylon War Raider', ('Lantern Reach', 'Nexo Cylon'), 'Nexus Logistics Ring'),
}
# Eventos ShipEvent en Endless Sky 0.11.4.
ASSIST = 1 << 0
DESTROY = 1 << 7
ENCOUNTER = 1 << 10


def verify(snapshot, mission, side, stage, system, group_present):
    carrier, first, second, wing = SHIPS[side]
    active_missions = [entry for entry in re.split(r'\n(?=\S)', snapshot) if entry.startswith('mission ')]
    name = f'\n\t\t\tname {carrier}\n'
    assert sum(entry.count(name) for entry in active_missions) == 1, carrier
    records, = (entry for entry in active_missions if entry.startswith(f'mission "{mission}"\n'))
    groups = [entry for entry in re.split(r'\n(?=\t[^\t\n])', records) if entry.startswith('\tnpc\n')]
    group, = (entry for entry in groups if name in entry)
    # Los cazas desplegados reciben el evento de encuentro. Los acoplados conservan
    # el sistema del portanaves en el guardado, pero carecen de ese evento en cubierta.
    ships = []
    for record in group.split('\n\t\tship ')[1:]:
        fields = dict(shlex.split(line.strip()) for line in record.splitlines()[1:]
                      if line.startswith(('\t\t\tname ', '\t\t\tsystem ', '\t\t\thull ', '\t\t\tactions ')))
        ships.append(fields)
    combat = stage in (2, 8)
    names = [carrier, first, second]
    if combat:
        names += [f'Guardia de cubierta {wing} {i}' for i in (1, 2)]
    assert [ship['name'] for ship in ships] == names, ships
    assert not any(f'\n\t\t{field}' in group for field in ('succeed ', 'fail ', 'accompany\n')), mission
    dormant = '\n\t\tto spawn\n' in group
    assert dormant != group_present, (mission, dormant)
    if group_present:
        assert all(ship['system'] == system and float(ship['hull']) > 0 for ship in ships), ships
        assert all(int(ship.get('actions', 0)) & ENCOUNTER for ship in ships), ships
    else:
        assert all(not (int(ship.get('actions', 0)) & ENCOUNTER) for ship in ships), ships
    if stage == 8:
        shuttle, = (entry for entry in groups if f'\n\t\t\tname "{RESCUE[side]}"\n' in entry)
        assert f'\n\t\tsucceed {ASSIST}\n' in shuttle and f'\n\t\tfail {DESTROY}\n' in shuttle, mission
        assert '\n\t\t\tderelict\n' in shuttle and f'\n\t\t\tsystem "{system}"\n' in shuttle, mission


def run(case, args):
    name = case.removesuffix('_sin_adscripcion')
    group_present = name == case
    side, stage, model, route, port = CASES[name]
    origin, home = BASES[side]
    mission = f'BSG33 {side} Veteran {stage}'
    low = side.lower()
    flags = [f'set "BSG32 {side} Flight 6: done"', f'set "BSG {side} Development 04: done"',
             f'set "bsg32 {low} advanced assigned"']
    if stage == 2:
        flags += [f'"bsg32 {low} Light choice" = 1']
    else:
        flags += [f'set "bsg33 {low} veteran assigned"', f'"bsg33 {low} veteran choice" = 1']
    flags += [f'set "BSG33 {side} Veteran {i}: done"' for i in range(1, stage)]
    if group_present and stage != 8:
        flags.append(f'set "bsg draft {low} naval assigned"')

    exercise = (janus.step('label aceptar') + janus.key('Return') + janus.step('apply', '"grupos aceptar" += 1')
                + janus.step('branch aceptar', '"grupos aceptar" < 12', f'not "{mission}: active"')
                + janus.check(f'has "{mission}: active"') + janus.depart('primera_salida'))
    # Las pruebas sin adscripcion de la salida de enlace vuelven a la base
    # para comprobar el filtro sin entrar en combate.
    if group_present:
        for i, system in enumerate(route):
            exercise += janus.jump(system, f'salto{i}')
        exercise += (janus.step('label espera') + janus.step('apply', '"grupos espera" += 1')
                     + janus.step('branch espera', '"grupos espera" < 720')
                     + janus.land(port, 'escala_prueba') + janus.check(f'has "{mission}: active"')
                     + janus.depart('guardar_escala'))
    else:
        exercise += janus.land(home, 'vuelta_base') + janus.check(f'has "{mission}: active"')
        exercise += janus.depart('guardar_base')

    config = args.out / case
    fixture = config / 'plugins/z_GruposPrueba/data'
    fixture.mkdir(parents=True)
    (config / 'plugins/Battlestar-Cyrannus').symlink_to(args.repo)
    (fixture / 'escenario.txt').write_text(janus.fixture(case, low, origin, home, exercise, flags=flags, ship=model))
    hints = (args.resources / 'data/_ui/help.txt').read_text().splitlines()
    (config / 'preferences.txt').write_text(''.join(f'"help: {hint.split(chr(34))[1]}" 1\n'
                                                    for hint in hints if hint.startswith('help "')))
    env = {**os.environ, 'SDL_VIDEODRIVER': 'offscreen', 'ALSOFT_DRIVERS': 'null', 'LIBGL_ALWAYS_SOFTWARE': '1'}
    command = [args.engine, '-r', args.resources, '-c', config, '--rng-seed', '360',
               '--tq-threads', '2', '--test', f'Janus {case}']
    log = config / 'motor.log'
    with log.open('w') as stream:
        subprocess.run(command, env=env, stdout=stream, stderr=subprocess.STDOUT, timeout=120, check=True)
    assert f'JANUS_OK_{case}' in log.read_text(), log
    verify((config / 'saves/a b.txt').read_text(), mission, side, stage, route[-1], group_present)
    print(f'{case} OK', flush=True)


def main():
    special = ('enlace_colonial_sin_adscripcion', 'enlace_cylon_sin_adscripcion')
    cases = (*CASES, *special)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('engine', type=lambda path: Path(path).absolute())
    parser.add_argument('resources', type=lambda path: Path(path).resolve())
    parser.add_argument('--repo', type=lambda path: Path(path).resolve(), default=HERE.parents[1])
    parser.add_argument('--out', type=lambda path: Path(path).resolve(), required=True)
    parser.add_argument('--case', choices=cases, action='append')
    args = parser.parse_args()
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(run, name, args) for name in args.case or cases]
        for job in jobs:
            job.result()


if __name__ == '__main__':
    main()
