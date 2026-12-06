#!/usr/bin/env python3
"""Ejecuta escenarios nativos de Frontier con pilotos aislados de prueba."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def step(command, *children):
    return f'\t\t{command}\n' + ''.join(f'\t\t\t{child}\n' for child in children)


def key(value):
    return step('input', f'key {value}')


def command(value):
    return step('input', f'command {value}')


def test(*conditions):
    return step('assert', *conditions)


def await_flag(flag, label):
    counter = f'bf wait {label}'
    return (step(f'label "{label}"') + step('apply', f'"{counter}" += 1')
            + step(f'branch "{label}"', f'"{counter}" < 150', f'not "{flag}"')
            + test(f'has "{flag}"'))


def settle_for_boarding():
    return (command('board') + step('label "boarding"') + step('apply', '"bf boarding wait" += 1')
            + step('branch "boarding"', '"bf boarding wait" < 2600') + key('d'))


def land(planet, label):
    return (step('navigate', f'"travel destination" "{planet}"') + command('land')
            + step(f'label "{label}"') + step(f'branch "{label}"', 'not "flagship landed"')
            + test(f'has "flagship planet: {planet}"'))


def jump(system, label):
    return (step('navigate', f'travel "{system}"') + command('jump') + step(f'label "{label}"')
            + step(f'branch "{label}"', f'not "flagship system: {system}"'))


def condition(side):
    return [f'set "bsg start {side.lower()}"', f'"reputation: BSG {side}" = 40']


def choice(second=False):
    return (key('Down') if second else '') + key('Return') + key('Return')


def pilot(case, system, planet, flags, exercise, ship='Bounder'):
    settings = '\n'.join(f'\t{line}' for line in flags)
    start = f'''start "bf_native_{case}"
	name "Frontier isolated fixture"
	description "Isolated test pilot"
	thumbnail "land/desert0"
	system "{system}"
	planet "{planet}"
	date 16 11 3013
	ship "{ship}"
	set "bf native scenario"
{settings}
	conversation
		"Frontier fixture."
		name
		"Ready."
			accept

test "Frontier {case}"
	status active
	sequence
'''
    enter = key('n') + key('Up') + key('s') + test('has "bf native scenario"')
    enter += key('a') + key('Tab') + key('b') + key('Return') + key('Return')
    return start + enter + exercise + step(f'debug "FRONTIER_OK_{case}"')


def story(case, side, origin_system, origin, dest_system, dest, mid, flags=(), outcome=None, via=None, ship='Bounder', alternate=False):
    route = key('d')
    if via:
        route += jump(via, 'via')
    if origin_system != dest_system:
        route += jump(dest_system, 'jumped')
    finish = (await_flag(f'{mid}: done', 'delivered') + (choice(second=alternate) if outcome else key('Return'))
              + (test(f'has "{outcome}"') if outcome else ''))
    exercise = choice() + test(f'has "{mid}: active"') + route + land(dest, 'landed') + finish
    return pilot(case, origin_system, origin, [*condition(side), *flags], exercise, ship=ship)


def pursuit_fixture(case, side, prefix, feud, start, early, repeat_travel, first_report, second_travel,
                    second_report, *, lost=False):
    phase1, phase2 = (f'BF {prefix} {stage}' for stage in ('Pursuit', 'Renewal'))
    state = f'bf {feud}'
    origin_system, origin = start
    report_system, report_port = first_report
    final_system, final_port = second_report
    setup = [*condition(side), f'set "{state} pursued"', f'"{state} next" = "days since epoch" + 10']
    exercise = key('d') + jump(early, 'before_time') + test(f'not "{phase1}: active"')
    exercise += step('apply', f'"{state} next" = "days since epoch"')
    for index, system in enumerate(repeat_travel):
        exercise += jump(system, f'first_{index}')
    exercise += test(f'has "{phase1}: active"')
    exercise += jump(report_system, 'first_safe') + land(report_port, 'first_report')
    exercise += await_flag(f'{phase1}: done', 'first_done') + test(f'"{state} next" == "days since epoch" + 5')
    exercise += key('Return') + key('d') + step('apply', f'"{state} next" = "days since epoch"')
    if lost:
        exercise += step('apply', f'set "{state} first lost"')
    for index, system in enumerate(second_travel):
        exercise += jump(system, f'second_{index}')
    exercise += await_flag(f'{phase2}: active', 'second_engaged')
    exercise += jump(final_system, 'second_safe') + land(final_port, 'second_report')
    exercise += await_flag(f'{phase2}: done', 'second_done') + key('Return') + choice()
    exercise += test(f'has "{state} closed"', f'has "BF {prefix} Settlement: declined"')
    return pilot(case, origin_system, origin, setup, exercise)


def cases():
    scanner_scenario = choice() + test('has "flagship attribute: outfit scan power"',
                                      'has "BF Lantern Cylon Verify: active"')
    no_scanner_scenario = key('Return') + test('not "flagship attribute: outfit scan power"',
                                               'not "BF Lantern Cylon Verify: offered"')
    convoy_boarding = (choice() + test('has "BF Convoy Trace: active"') + key('d')
                       + jump('Alecto Fields', 'recorder_system') + settle_for_boarding()
                       + jump('Kestrel Basin', 'witness_system') + land('Kestrel Basin Anchorage', 'witness_landed')
                       + await_flag('BF Convoy Trace: done', 'recorder_delivered'))
    node_assistance = (choice() + test('has "BF Node Field: active"') + key('d')
                       + jump('Foundry Road', 'beacon_system') + settle_for_boarding()
                       + land('Foundry Road Anchorage', 'beacon_landed')
                       + await_flag('BF Node Field: done', 'beacon_delivery'))
    relay = (key('d') + jump('Lantern Reach', 'relay_jump') + await_flag('BF Discovery Lantern Relay: active', 'relay_open')
             + land('Lantern Anchorage', 'relay_landed') + await_flag('BF Discovery Lantern Relay: done', 'relay_delivered')
             + test('has "bf discovered lantern relay"'))
    return {
        'echoes_deposit': story('echoes_deposit', 'Colonial', 'Vigil Narrows', 'BSG Vigil Stone',
                                 'Silent Meridian', 'Silent Meridian Anchorage', 'BF Echoes Deposit',
                                 flags=('set "BF Echoes Survey: done"',)),
        'demeter_return': story('demeter_return', 'Colonial', 'Pelagos', 'Pelagos Anchorage',
                                'Demeter Reach', 'Demeter Reach Anchorage', 'BF Dawn Return',
                                flags=('set "BF Dawn Pressure: done"',)),
        'fragments_route': story('fragments_route', 'Cylon', 'Dark Sound', 'Dark Sound Anchorage',
                                 'Last Lantern', 'Last Lantern Anchorage', 'BF Fragments Route',
                                 flags=('set "BF Fragments Read: done"',), outcome='bf fragments guarded'),
        'heat_route': story('heat_route', 'Cylon', 'Ash Refinery', 'Ash Refinery Anchorage',
                            'Obsidian Works', 'Obsidian Works Anchorage', 'BF Heat Observe', via='Murmur Shelf'),
        'lantern_witnesses': story('lantern_witnesses', 'Colonial', 'Lantern Reach', 'Lantern Anchorage',
                                   'Asterion Rim', 'Asterion Rim Anchorage', 'BF Lantern Colonial Witnesses',
                                   flags=('set "BF Lantern Colonial Rescue: done"',), ship='Star Queen', via='Sector Cylon'),
        'discovery_relay': pilot('discovery_relay', 'Ferrum Relay', 'Ferrum Relay Anchorage', [], relay),
        'convoy_boarding': pilot('convoy_boarding', 'Harvest Road', 'Harvest Road Anchorage',
                                 [*condition('Colonial'), 'set "LV Colonial Supply Arc 1: done"'],
                                 convoy_boarding, ship='Colonial Raptor (Artillery)'),
        'node_assistance': pilot('node_assistance', 'Ferrum Relay', 'Ferrum Relay Anchorage',
                                 condition('Cylon'), node_assistance, ship='Cylon Heavy Raider (Artillery)'),
        'lantern_scanner': pilot('lantern_scanner', 'Lantern Reach', 'Lantern Anchorage',
                                 condition('Cylon'), scanner_scenario, ship='Cylon Spectre'),
        'lantern_no_scanner': pilot('lantern_no_scanner', 'Lantern Reach', 'Lantern Anchorage',
                                    condition('Cylon'), no_scanner_scenario),
        'tauron_disputed': story('tauron_disputed', 'Colonial', 'Paso de Tauron', 'Tauron Ore Exchange',
                                  'Pelagos', 'Pelagos Anchorage', 'BF Tauron Origin',
                                  flags=('set "BSG32 Colonial Flight 6: done"',),
                                  outcome='bf tauron pursued', alternate=True),
        'echo_disputed': story('echo_disputed', 'Cylon', 'Cold Crucible', 'Cold Crucible Anchorage',
                                'Murmur Shelf', 'Murmur Shelf Anchorage', 'BF Echo Origin',
                                flags=('set "BSG32 Cylon Flight 6: done"',),
                                outcome='bf eco pursued', alternate=True),
        'tauron_pursuit': pursuit_fixture(
            'tauron_pursuit', 'Colonial', 'Tauron', 'tauron', ('Paso de Tauron', 'Tauron Ore Exchange'),
            'Harvest Road', ('Paso de Tauron', 'Pelagos'), ('Paso de Tauron', 'Tauron Ore Exchange'),
            ('Sable Mill', 'Alecto Fields'), ('Sable Mill', 'Sable Mill Anchorage')),
        'echo_pursuit': pursuit_fixture(
            'echo_pursuit', 'Cylon', 'Echo', 'eco', ('Foundry Road', 'Foundry Road Anchorage'),
            'Cold Crucible', ('Red Silo', 'Cold Crucible'), ('Murmur Shelf', 'Murmur Shelf Anchorage'),
            ('Ash Refinery',), ('Obsidian Works', 'Obsidian Works Anchorage'), lost=True),
        'tauron_origin': story('tauron_origin', 'Colonial', 'Paso de Tauron', 'Tauron Ore Exchange',
                               'Pelagos', 'Pelagos Anchorage', 'BF Tauron Origin',
                               flags=('set "BSG32 Colonial Flight 6: done"',), outcome='bf tauron closed'),
        'echo_origin': story('echo_origin', 'Cylon', 'Cold Crucible', 'Cold Crucible Anchorage',
                             'Murmur Shelf', 'Murmur Shelf Anchorage', 'BF Echo Origin',
                             flags=('set "BSG32 Cylon Flight 6: done"',), outcome='bf eco closed'),
        'historic_survey': story('historic_survey', 'Colonial', 'Sable Mill', 'Sable Mill Anchorage',
                                 'Vigil Narrows', 'BSG Vigil Stone', 'BF Echoes Survey'),
        'convoy_witness': story('convoy_witness', 'Colonial', 'Kestrel Basin', 'Kestrel Basin Anchorage',
                                'Harvest Road', 'Harvest Road Anchorage', 'BF Convoy Witness',
                                flags=('set "BF Convoy Trace: done"', 'set "LV Colonial Supply Arc 1: done"'),
                                outcome='bf convoy sealed', ship='Star Queen'),
        'node_review': story('node_review', 'Cylon', 'Foundry Road', 'Foundry Road Anchorage',
                             'Cold Crucible', 'Cold Crucible Anchorage', 'BF Node Review',
                             flags=('set "BF Node Field: done"',), outcome='bf node narrow', via='Red Silo'),
        'lantern_key': story('lantern_key', 'Cylon', 'Lantern Reach', 'Lantern Anchorage',
                             'Ferrum Relay', 'Ferrum Relay Anchorage', 'BF Lantern Cylon Key',
                             flags=('set "BF Lantern Cylon Verify: done"',), outcome='bf lantern joint custody'),
        'frost': pilot('frost', 'Cinder Gate', 'BSG Cinder Frost', [],
                      key('Return') + test('has "BF Discovery Frost: declined"', 'has "bf discovered frost"')),
        'tauron_closure': pilot('tauron_closure', 'Sable Mill', 'Sable Mill Anchorage',
                                 [*condition('Colonial'), 'set "BF Tauron Renewal: done"', 'set "bf tauron pursued"'],
                                 choice(second=True) + test('has "BF Tauron Settlement: declined"', 'has "bf tauron closed"',
                                                           'has "bf tauron public"', 'not "bf tauron settlement"')
                                 + key('Return') + key('d') + jump('Alecto Fields', 'reentered')
                                 + test('not "BF Tauron Pursuit: active"', 'not "BF Tauron Renewal: active"')),
        'echo_closure': pilot('echo_closure', 'Obsidian Works', 'Obsidian Works Anchorage',
                               [*condition('Cylon'), 'set "BF Echo Renewal: done"', 'set "bf eco pursued"'],
                               choice() + test('has "BF Echo Settlement: declined"', 'has "bf eco closed"',
                                               'has "bf eco settlement"', 'not "bf eco public"')
                               + key('Return') + key('d') + jump('Ash Refinery', 'reentered')
                               + test('not "BF Echo Pursuit: active"', 'not "BF Echo Renewal: active"')),
    }


def run(case, fixture, args):
    with TemporaryDirectory(prefix=f'frontier-{case}-') as temp:
        config = Path(temp)
        fixture_dir = config / 'plugins/z_FrontierFixture/data'
        fixture_dir.mkdir(parents=True)
        (config / 'plugins/Battlestar-Cyrannus').symlink_to(args.repo)
        (fixture_dir / 'scenario.txt').write_text(fixture, encoding='ascii')
        help_l = [f'"help: {line.split(chr(34))[1]}" 1' for line in
                  (args.resources / 'data/_ui/help.txt').read_text().splitlines() if line.startswith('help "')]
        (config / 'preferences.txt').write_text('\n'.join(help_l) + '\n')
        log = args.out / f'{case}.log'
        env = {**os.environ, 'SDL_VIDEODRIVER': 'offscreen',
               'ALSOFT_DRIVERS': 'null', 'LIBGL_ALWAYS_SOFTWARE': '1'}
        command_args = [args.engine, '-r', args.resources, '-c', config, '--test']
        with log.open('w') as stream:
            result = subprocess.run([*command_args, f'Frontier {case}'], env=env, stdout=stream,
                                    stderr=subprocess.STDOUT, timeout=110, check=False)
        if result.returncode or f'FRONTIER_OK_{case}' not in log.read_text():
            return False
        if case != 'echo_closure':
            return True

        # Launch again with the autosave created on departure from Obsidian.
        reload_fixture = ('test "Frontier reload"\n\tstatus active\n\tsequence\n'
                          + key('l') + key('l') + test('has "bf eco closed"', 'has "bf eco settlement"',
                                                       'has "BF Echo Settlement: declined"')
                          + step('debug "FRONTIER_OK_reload"'))
        (fixture_dir / 'reload.txt').write_text(reload_fixture, encoding='ascii')
        reload_log = args.out / 'echo_reload.log'
        with reload_log.open('w') as stream:
            result = subprocess.run([*command_args, 'Frontier reload'], env=env, stdout=stream,
                                    stderr=subprocess.STDOUT, timeout=110, check=False)
        return result.returncode == 0 and 'FRONTIER_OK_reload' in reload_log.read_text()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('engine', type=lambda path: Path(path).absolute())
    parser.add_argument('resources', type=lambda path: Path(path).resolve())
    parser.add_argument('--repo', type=lambda path: Path(path).resolve(), default=Path(__file__).resolve().parents[2])
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--case', choices=cases(), action='append')
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    scenarios = cases()
    selected = args.case or list(scenarios)
    passed = True
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        jobs = {key: pool.submit(run, key, scenarios[key], args) for key in selected}
        for key, future in jobs.items():
            try:
                ok = future.result()
            except subprocess.TimeoutExpired:
                ok = False
            print(f'{key} {"OK" if ok else "FAIL"}', flush=True)
            passed &= ok
    return 0 if passed else 1


if __name__ == '__main__':
    raise SystemExit(main())
