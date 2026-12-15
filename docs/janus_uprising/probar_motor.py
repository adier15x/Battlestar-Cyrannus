#!/usr/bin/env python3
"""Escenarios de Jano en Endless Sky 0.11.4 con pilotos temporales."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def step(action, *children):
    return f'\t\t{action}\n' + ''.join(f'\t\t\t{child}\n' for child in children)


def key(value):
    return step('input', f'key {value}')


def cmd(value):
    return step('input', f'command {value}')


def check(*values):
    return step('assert', *values)


def wait(flag, label, limit=3500):
    count = f'ju frames {label}'
    return (step('label '+label) + step('apply', f'"{count}" += 1')
            + step('branch '+label, f'"{count}" < {limit}', f'not "{flag}"') + check(f'has "{flag}"'))


def jump(system, label):
    return step('navigate', f'travel "{system}"') + cmd('jump') + wait(f'flagship system: {system}', label)


def land(planet, label):
    return (step('navigate', f'"travel destination" "{planet}"') + cmd('land')
            + wait('flagship landed', label) + check(f'has "flagship planet: {planet}"'))


def depart(label):
    # Landing can leave port notices above the departure controls.
    attempts = f'ju departure attempts {label}'
    return (step(f'label "{label}"') + key('Return') + key('d')
            + step('apply', f'"{attempts}" += 1')
            + step(f'branch "{label}"', f'"{attempts}" < 12', 'has "flagship landed"')
            + check('not "flagship landed"'))


def board():
    return (step('label approach') + step('apply', '"ju approach wait" += 1')
            + step('branch approach', '"ju approach wait" < 90')
            + cmd('board') + step('label boarding') + step('apply', '"ju boarding wait" += 1')
            + step('branch boarding', '"ju boarding wait" < 3000') + key('d'))


def accept(mission):
    condition = f'"BSG JU {mission}: active"'
    return (step('label accepting') + key('Return')
            + step('apply', '"ju offer confirmations" += 1')
            + step('branch accepting', '"ju offer confirmations" < 12', f'not {condition}')
            + check(f'has {condition}'))


def done(mission, *conditions):
    return wait(f'BSG JU {mission}: done', 'reported', 150) + check(*conditions)


def fixture(case, side, system, planet, exercise, *, flags=(), events=(), ship='Bounder'):
    sets = list(flags)
    if side:
        sets += [f'set "bsg start {side}"', f'"reputation: BSG {side.title()}" = 40']
    set_text = ''.join(f'\t{line}\n' for line in sets)
    data = f'''start "ju_fixture_{case}"
	name "Janus isolated fixture"
	description "Isolated test pilot"
	thumbnail "land/desert0"
	system "{system}"
	planet "{planet}"
	date 16 11 3013
	ship "{ship}"
	set "ju native scenario"
{set_text}	conversation
		"Janus fixture."
		name
		"Ready."
			accept

test "Janus {case}"
	status active
	sequence
'''
    data += key('n') + key('Up') + key('s') + check('has "ju native scenario"')
    data += key('a') + key('Tab') + key('b') + key('Return') + key('Return')
    data += exercise + step(f'debug "JANUS_OK_{case}"')
    for index, event in enumerate(events):
        data += f'''mission "A JU fixture {index:02}"
	landing
	invisible
	non-blocking
	source "{planet}"
	to offer
		has "ju native scenario"
	on offer
		event "BSG JU {event}" 0
		fail
'''
    return data


def cases():
    a = (jump('Vigil Narrows','vigil') + jump('Sable Mill','sable')
         + board() + jump('Alecto Fields','alecto') + land('Alecto Fields Anchorage','landed'))
    b = (accept('Cylon Exposure') + depart('murmur_departure') + jump('Cold Crucible','cold') + board()
         + jump('Foundry Road','foundry') + land('Foundry Road Anchorage','landed'))
    custody = (accept('Cylon Custody') + key('d') + jump('Cold Crucible','cold') + land('Cold Crucible Anchorage','stopover')
               + key('d') + jump('Murmur Shelf','murmur') + land('Murmur Shelf Anchorage','landed')
               + done('Cylon Custody','has "bsg janus cold supply cut"','not "bsg janus cold recovered"'))
    recovery = (accept('Cylon Recovery') + key('d') + jump('Cold Crucible','cold') + board()
                + land('Cold Crucible Anchorage','landed')
                + done('Cylon Recovery','has "bsg janus cold recovered"','not "bsg janus collapsed"'))
    rebuild = (accept('Colonial Rebuild') + key('d') + jump('Sable Mill','sable') + land('Sable Mill Anchorage','landed')
               + done('Colonial Rebuild','has "bsg janus sable rebuilt"','not "bsg undertow invasion active"'))
    rebel_gov = ('has "flagship planet government: BSG Janus Directorate"',
                 'has "flagship system government: BSG Janus Directorate"')
    home_gov = ('has "flagship planet government: BSG Colonial"',
                'has "flagship system government: BSG Colonial"')
    public_save = (wait('bsg janus public','transition', 100)
                   + check('"reputation: BSG Janus Directorate" < 0','not "bsg janus collapsed"',*rebel_gov) + key('d'))
    closure = (wait('bsg janus collapsed','closure', 100)
               + check('has "bsg janus sable recovered"','has "bsg janus cold recovered"',
                       'not "bsg janus public"','not "bsg undertow invasion active"',*home_gov) + key('d'))
    revolt = ('has "bsg janus public"', 'has "event: BSG JU Public Uprising"', 'not "bsg undertow invasion active"')
    settlement = accept('Colonial Settlement') + key('d')
    for idx, place in enumerate(('Vigil Narrows', 'Ragnar Belt', 'Unlit Archive', 'Lantern Reach')):
        settlement += jump(place, f'outbound{idx}')
    settlement += land('Lantern Anchorage','lantern') + depart('lantern_departure')
    for idx, place in enumerate(('Ferrum Relay', 'Foundry Road', 'Cold Crucible')):
        settlement += jump(place, f'crossing{idx}')
    settlement += board() + jump('Foundry Road','return_foundry') + land('Foundry Road Anchorage','return_landed')
    settlement += (done('Colonial Settlement','has "bsg janus collapsed"','has "bsg janus sable recovered"',
                        'has "bsg janus cold recovered"','not "bsg janus public"','not "bsg undertow invasion active"',
                        '"reputation: BSG Cylon" < 0') + key('Return') + key('Return')
                   + check('has "bsg janus public findings"'))
    bridge_flags = ('set "BSG Colonial Changing Front 5: done"','set "event: BSG Colonial Lines Shift 5"',
                    '"bsg cylon systems held" = 3')
    forgewater_flags = ('set "bsg jano colonial resolved"', 'set "bsg31 met iria"',
                        'set "bsg port heard forgewater_iria"')
    exposure = a + done('Colonial Exposure','has "bsg janus colonial proof"',*revolt)
    supply = (key('Return') + key('Return') + check('has "LV Colonial Supply Arc 3: active"'))
    return {
        'bridge_before': fixture('bridge_before','colonial','Caprica (BSG)','Caprica (BSG)',
                                 check('not "bsg colonial distress pending"','not "bsg undertow invasion active"'),
                                 flags=bridge_flags),
        'bridge_after': fixture('bridge_after','colonial','Caprica (BSG)','Caprica (BSG)',
                                wait('bsg colonial distress pending','bridge',150)
                                + check('"scheduled event: BSG Colonial Three Lights Distress" > 0',
                                        'not "bsg undertow invasion active"'),
                                flags=(*bridge_flags,'set "bsg janus collapsed"')),
        'colonial_settlement': fixture('colonial_settlement','colonial','Sable Mill','Sable Mill Anchorage',settlement,
                                       flags=('set "BSG JU Colonial Recovery: done"','set "bsg janus public"'),
                                       events=('Public Uprising','Sable Recovery'),ship='Colonial Glaive'),
        'colonial_exposure': fixture('colonial_exposure','colonial','Forgewater','Forgewater Anchorage',
                                     accept('Colonial Exposure') + depart('forgewater_departure') + exposure,
                                     flags=forgewater_flags,ship='Colonial Raptor (Artillery)'),
        'colonial_exposure_with_supply': fixture('colonial_exposure_with_supply','colonial','Forgewater',
                                     'Forgewater Anchorage',accept('Colonial Exposure') + supply
                                     + depart('forgewater_departure') + exposure,
                                     flags=(*forgewater_flags,'set "LV Colonial Supply Arc 2: done"'),
                                     ship='Colonial Raptor (Artillery)'),
        'cylon_exposure': fixture('cylon_exposure','cylon','Murmur Shelf','Murmur Shelf Anchorage',
                                  b+done('Cylon Exposure','has "bsg janus cylon proof"',*revolt),
                                  flags=('set "bsg jano cylon resolved"',),ship='Cylon Heavy Raider (Artillery)'),
        'cylon_custody': fixture('cylon_custody','cylon','Foundry Road','Foundry Road Anchorage',custody,
                                 flags=('set "BSG JU Cylon Exposure: done"','set "bsg janus public"'),
                                 events=('Public Uprising',)),
        'cylon_recovery': fixture('cylon_recovery','cylon','Murmur Shelf','Murmur Shelf Anchorage',recovery,
                                  flags=('set "BSG JU Cylon Custody: done"','set "bsg janus public"'),
                                  events=('Public Uprising','Cold Supply Cut'),ship='Cylon Heavy Raider (Artillery)'),
        'colonial_rebuild': fixture('colonial_rebuild','colonial','Vigil Narrows','Vigil Listening Post',rebuild,
                                    flags=('set "bsg janus collapsed"','set "bsg janus sable recovered"',
                                           'set "BSG JU Colonial Silence: done"')),
        'public_save': fixture('public_save','','Sable Mill','Sable Mill Anchorage',public_save,
                               events=('Public Uprising','Sable Supply Cut')),
        'closure_save': fixture('closure_save','','Sable Mill','Sable Mill Anchorage',closure,
                                events=('Public Uprising','Sable Recovery','Cold Recovery','Collapse')),
    }


def native(args, config, name, log):
    env = {**os.environ, 'SDL_VIDEODRIVER': 'offscreen', 'ALSOFT_DRIVERS': 'null', 'LIBGL_ALWAYS_SOFTWARE': '1'}
    with log.open('w') as stream:
        rc = subprocess.run([args.engine, '-r', args.resources, '-c', config, '--rng-seed', '360', '--test', name],
                            env=env, stdout=stream, stderr=subprocess.STDOUT, timeout=150, check=False).returncode
    return rc == 0 and f'JANUS_OK_{name.removeprefix("Janus ")}' in log.read_text()


def run(case, scenario, args):
    with TemporaryDirectory(prefix=f'janus-{case}-') as temp:
        config = Path(temp)
        fixtures = config / 'plugins/z_JanusFixture/data'
        fixtures.mkdir(parents=True)
        (config / 'plugins/Battlestar-Cyrannus').symlink_to(args.repo)
        (fixtures / 'scenario.txt').write_text(scenario, encoding='ascii')
        prefs = [f'"help: {line.split(chr(34))[1]}" 1'
                 for line in (args.resources / 'data/_ui/help.txt').read_text().splitlines() if line.startswith('help "')]
        (config / 'preferences.txt').write_text('\n'.join(prefs)+'\n')
        if not native(args,config,f'Janus {case}',args.out / f'{case}.log'):
            return False
        if case not in {'public_save', 'closure_save'}:
            return True
        saved = config / 'saves/a b.txt'
        if not saved.exists():
            return False
        snapshot = saved.read_text()
        required = (('Public Uprising', 'Sable Supply Cut') if case == 'public_save'
                    else ('Public Uprising', 'Sable Recovery', 'Cold Recovery', 'Collapse'))
        changes = snapshot.partition('\nchanges\n')[2].partition('\neconomy\n')[0]
        (args.out / f'{case}_changes.txt').write_text(changes)
        recorded = [line.strip() for line in changes.splitlines() if line.strip().startswith('event "BSG JU ')]
        if recorded != [f'event "BSG JU {event}"' for event in required]:
            return False
        if case != 'closure_save':
            return True
        reload_data = ('test "Janus reload"\n\tstatus active\n\tsequence\n'+key('l')+key('l')
                       +check('has "bsg janus collapsed"','has "bsg janus cold recovered"',
                              'has "bsg janus sable recovered"','not "bsg janus public"',
                              'not "bsg undertow invasion active"', 'has "flagship system government: BSG Colonial"',
                              'has "flagship planet government: BSG Colonial"')+step('debug "JANUS_OK_reload"'))
        (fixtures / 'reload.txt').write_text(reload_data,encoding='ascii')
        return native(args,config,'Janus reload',args.out / 'reload.log')


def main():
    scenarios=cases()
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('engine',type=lambda value:Path(value).absolute())
    parser.add_argument('resources',type=lambda value:Path(value).resolve())
    parser.add_argument('--repo',type=lambda value:Path(value).resolve(),default=Path(__file__).resolve().parents[2])
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--case',choices=scenarios,action='append')
    parser.add_argument('--workers',type=int,default=2)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    passed=True
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        jobs={case:pool.submit(run,case,scenarios[case],args) for case in args.case or scenarios}
        for case,job in jobs.items():
            try:
                result=job.result()
            except subprocess.TimeoutExpired:
                result=False
            print(f'{case} {"OK" if result else "FAIL"}',flush=True)
            passed &= result
    return 0 if passed else 1


if __name__=='__main__':
    raise SystemExit(main())
