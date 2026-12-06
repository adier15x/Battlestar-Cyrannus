#!/usr/bin/env python3
"""Pruebas dirigidas en Endless Sky v0.11.4 con pilotos temporales."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def step(action, *children):
    return f"\t\t{action}\n" + "".join(f"\t\t\t{child}\n" for child in children)


def key(value):
    return step("input", f"key {value}")


def command(value):
    return step("input", f"command {value}")


def check(*conditions):
    return step("assert", *conditions)


def wait(condition, label, timeout=5500):
    count = f"zk elapsed {label}"
    return (step(f"label {label}") + step("apply", f'"{count}" += 1')
            + step(f"branch {label}", f'"{count}" < {timeout}', f'not "{condition}"')
            + check(f'has "{condition}"'))


def jump(system, label):
    return (step("navigate", f'travel "{system}"') + command("jump")
            + wait(f"flagship system: {system}", label))


def land(planet, label):
    return (step("navigate", f'"travel destination" "{planet}"') + command("land")
            + wait("flagship landed", label) + check(f'has "flagship planet: {planet}"'))


def traverse(destination, label):
    return (check('has "landing access: BSG ZK Aperture"', 'has "visited planet: BSG ZK Aperture"')
            + step("navigate", f'travel "{destination}"') + command("jump")
            + wait(f"flagship system: {destination}", label, 2200))


def pause(label, period):
    count = f"zk pause {label}"
    return step(f"label {label}") + step("apply", f'"{count}" += 1') + step("branch "+label, f'"{count}" < {period}')


def accept(identifier, prefix="BSG ZK"):
    active = f"{prefix} {identifier}: active"
    return (step("label click_accept") + key("Return") + step("apply", '"zk accept presses" += 1')
            + step("branch click_accept", '"zk accept presses" < 5', f'not "{active}"')
            + wait(active, "accepted", 120))


def finish(identifier, *conditions):
    return wait(f"BSG ZK {identifier}: done", "delivered", 200) + check(*conditions)


def fixture(case, system, planet, exercise, *, flags=(), events=(), hull="Bounder"):
    properties = "".join(f"\t{flag}\n" for flag in flags)
    data = f'''start "zk_{case}"
	name "Prueba de Cyrannus"
	description "Piloto temporal"
	thumbnail "land/desert0"
	system "{system}"
	planet "{planet}"
	date 16 11 3013
	ship "{hull}"
	set "zk native fixture"
{properties}	conversation
		"Prueba."
		name
		"Listo."
			accept

test "ZK {case}"
	status active
	sequence
'''
    data += key("n") + key("Up") + key("s") + check('has "zk native fixture"')
    data += key("a") + key("Tab") + key("b") + key("Return") + key("Return")
    data += exercise + step(f'debug "ZK_OK_{case}"')
    for index, event in enumerate(events):
        data += f'''mission "A ZK fixture {index:02}"
	landing
	invisible
	non-blocking
	source "{planet}"
	to offer
		has "zk native fixture"
	on offer
		event "{event}" 0
		fail
'''
    return data


def redock(planet):
    return key("d") + step("label depart") + step("branch depart", 'has "flagship landed"') + land(planet, "redock")


def cases():
    shut = ('not "bsg zhakor breach confirmed"', 'not "bsg undertow invasion active"',
            'not "bsg zhakor aperture open"', 'not "landing access: BSG ZK Aperture"')
    colonial = ('set "bsg start colonial"', '"reputation: BSG Colonial" = 40',
                'set "BSG Colonial Archive Recovery: done"')
    cylon = ('set "bsg start cylon"', '"reputation: BSG Cylon" = 40',
             'set "BSG Cylon Archive Recovery: done"')
    opening = ('set "bsg undertow finale released"',)
    route = ('BSG Palimpsest Approach Open', 'BSG Palimpsest Vault Open')
    route_out = (jump("Coldwell", "coldwell") + jump("Palimpsest Approach", "approach")
                 + jump("Palimpsest Vault", "vault") + step('debug "ZK_REACHED_VAULT"')
                 + traverse("BSG ZK Second Sky", "crossing"))
    route_home = (traverse("Palimpsest Vault", "home") + jump("Palimpsest Approach", "outapproach")
                  + jump("Coldwell", "outcold") + jump("Mercy Reach", "outmercy") + land("Port Mercy", "landed"))
    colonial_route = (route_out + land("Baliza de regreso", "beacon") + pause("shore_dialog", 40)
                      + key("Return") + key("d") + pause("shore_depart", 30) + route_home)
    cylon_route = (route_out + pause("board_approach", 90) + command("board") + pause("onboard", 1100)
                   + key("Return") + key("d") + pause("board_depart", 30) + route_home)
    attack = ('BSG ZK Local Breach', 'BSG ZK Corridor Attack')
    evacuation = fixture(
        "sealed_return", "Palimpsest Vault", "Palimpsest Archive",
        redock("Palimpsest Archive") + key("d") + traverse("BSG ZK Second Sky", "crossing")
        + land("Baliza de regreso", "beacon")
        + wait("event: BSG ZK Seal Aperture", "seal", 160) + key("d")
        + step("navigate", '"travel destination" "BSG ZK Aperture"') + command("land")
        + wait("flagship system: Palimpsest Vault", "evacuated", 2400)
        + check('not "landing access: BSG ZK Aperture"'),
        events=(*route, "BSG ZK Controlled Aperture"),
        flags=('"reputation: BSG Archive Wardens" = 30',),
    ) + """
mission "A ZK test seal"
	landing
	invisible
	non-blocking
	source "Baliza de regreso"
	to offer
		has "zk native fixture"
		has "bsg zhakor aperture open"
	on offer
		event "BSG ZK Seal Aperture" 0
		fail
"""
    return {
        "sealed_return": evacuation,
        **{
            f"{side.casefold()}_prelude": fixture(
                f"{side.casefold()}_prelude", "Mercy Reach", "Port Mercy",
                accept(f"{side} Undertow Prelude 2", prefix="BSG") + check(*shut),
                flags=(f'set "bsg start {side.casefold()}"',
                       f'"reputation: BSG {side}" = 40',
                       f'"reputation: BSG {other}" = -40',
                       f'set "BSG {side} Undertow Prelude 1: done"'),
            )
            for side, other in (("Colonial", "Cylon"), ("Cylon", "Colonial"))
        },
        "quiet": fixture("quiet", "Caprica (BSG)", "Caprica (BSG)",
                         check(*shut, 'not "BSG ZK Colonial Rupture: active"'), flags=colonial),
        "late_notice": fixture("late_notice", "Coldwell", "Coldwell Exchange",
                              wait("bsg undertow finale released", "notice", 160) + check(*shut),
                              events=("BSG Colonial Three Lights Distress",)),
        "colonial_breach": fixture("colonial_breach", "Caprica (BSG)", "Caprica (BSG)",
                                   accept("Colonial Rupture") + key("d")
                                   + jump("Picon (BSG)", "picon") + jump("Armisticio", "armistice")
                                   + jump("Forgewater", "forge") + jump("Vigil Narrows", "vigil")
                                   + jump("Silent Meridian", "meridian") + land("Silent Meridian Anchorage", "refuel") + key("d")
                                   + jump("Tethys Ice", "tethys")
                                   + jump("Needle Crossing", "needle") + jump("Coldwell", "cold")
                                   + pause("transmission", 40) + key("Return") + pause("transmission_end", 20)
                                   + land("Coldwell Exchange", "landed")
                                   + finish("Colonial Rupture", 'not "bsg undertow invasion active"')
                                   + wait("bsg zhakor breach confirmed", "breach", 120),
                                   flags=(*colonial, *opening)),
        "cylon_breach_offer": fixture("cylon_breach_offer", "Sector Cylon", "Cylon Bastion",
                                    accept("Cylon Rupture") + check(*shut), flags=(*cylon, *opening)),
        "occupation": fixture("occupation", "Coldwell", "Coldwell Ore Siding",
                              wait("bsg undertow invasion active", "assault", 150)
                              + check('has "bsg zhakor breach confirmed"',
                                      'has "flagship planet government: BSG The Undertow"',
                                      '"reputation: BSG The Undertow" < 0',
                                      'not "landing access: Coldwell Ore Siding"',
                                      'has "landing access: Coldwell Exchange"') + key("d"),
                              events=attack),
        "colonial_lift": fixture("colonial_lift", "Coldwell", "Coldwell Exchange",
                                 redock("Coldwell Exchange") + accept("Colonial Evacuation") + key("d")
                                 + jump("Mercy Reach", "mercy") + land("Mercy Cooperative Dock", "docked")
                                 + finish("Colonial Evacuation", 'has "bsg undertow invasion active"'),
                                 flags=(*colonial, 'set "BSG Colonial Undertow 22: done"'), events=attack),
        "colonial_transit": fixture("colonial_transit", "Mercy Reach", "Port Mercy",
                                     redock("Port Mercy") + accept("Colonial Other Shore") + key("d") + colonial_route
                                     + finish("Colonial Other Shore", 'has "bsg zhakor aperture open"'),
                                     flags=(*colonial, 'set "BSG Colonial Vault Sortie 2: done"',
                                            'set "bsg zhakor breach confirmed"'),
                                     events=(*route, "BSG ZK Controlled Aperture")),
        "cylon_survey_offer": fixture("cylon_survey_offer", "Mercy Reach", "Port Mercy",
                                     redock("Port Mercy") + accept("Cylon Other Shore") + check('has "bsg zhakor aperture open"'),
                                     flags=(*cylon, 'set "BSG Cylon Vault Sortie 2: done"',
                                            'set "bsg zhakor breach confirmed"'),
                                     events=(*route, "BSG ZK Controlled Aperture")),
        "cylon_transit": fixture("cylon_transit", "Mercy Reach", "Port Mercy",
                                  redock("Port Mercy") + accept("Cylon Other Shore") + key("d") + cylon_route
                                  + finish("Cylon Other Shore", 'has "bsg zhakor aperture open"'),
                                  flags=(*cylon, 'set "BSG Cylon Vault Sortie 2: done"',
                                         'set "bsg zhakor breach confirmed"'),
                                  events=(*route, "BSG ZK Controlled Aperture")),
        "public_record": fixture("public_record", "Coldwell", "Coldwell Exchange",
                                  accept("Silent Receiver") + key("d") + jump("Mercy Reach", "mercy")
                                  + land("Mercy Cooperative Dock", "cooperative")
                                  + finish("Silent Receiver", 'has "bsg zhakor public roll"',
                                           'not "bsg zhakor sealed roll"', 'not "bsg undertow invasion active"'),
                                  flags=('set "bsg undertow defeated"',)),
        "contained": fixture("contained", "Coldwell", "Coldwell Ore Siding",
                             wait("bsg zhakor rebuilding", "closure", 160)
                             + check('has "bsg undertow defeated"', 'has "landing access: Coldwell Ore Siding"',
                                     'has "flagship planet government: BSG Free Berths"',
                                     'not "bsg zhakor aperture open"', 'not "bsg undertow invasion active"',
                                     'not "landing access: BSG ZK Aperture"', '"reputation: BSG Cylon" < 0') + key("d"),
                             flags=('set "bsg undertow defeated"',), events=(*attack,
                                 "BSG ZK Corridor Relief", *route, "BSG ZK Controlled Aperture",
                                 "BSG ZK Seal Aperture", "BSG ZK Expedition Contained")),
        "janus_before": fixture("janus_before", "Caprica (BSG)", "Caprica (BSG)",
                                check(*shut, 'not "bsg colonial distress pending"'),
                                flags=(*colonial, 'set "BSG Colonial Changing Front 5: done"',
                                       'set "event: BSG Colonial Lines Shift 5"', '"bsg cylon systems held" = 3')),
        "janus_after": fixture("janus_after", "Caprica (BSG)", "Caprica (BSG)",
                               wait("bsg colonial distress pending", "scheduled", 160) + check(*shut),
                               flags=(*colonial, 'set "BSG Colonial Changing Front 5: done"',
                                      'set "event: BSG Colonial Lines Shift 5"', '"bsg cylon systems held" = 3',
                                      'set "bsg janus collapsed"')),
    }


def launch(args, config, case):
    env = {**os.environ, "SDL_VIDEODRIVER": "offscreen", "ALSOFT_DRIVERS": "null",
           "LIBGL_ALWAYS_SOFTWARE": "1"}
    log = args.out / f"{case}.log"
    with log.open("w") as stream:
        result = subprocess.run([args.engine, "-r", args.resources, "-c", config, "--test", f"ZK {case}"],
                                env=env, stdout=stream, stderr=subprocess.STDOUT, timeout=220, check=False)
    return result.returncode == 0 and f"ZK_OK_{case}" in log.read_text()


def run(case, scenario, args):
    with TemporaryDirectory(prefix=f"zk-{case}-") as temp:
        config = Path(temp)
        fixtures = config / "plugins" / "z_ZKFixture" / "data"
        fixtures.mkdir(parents=True)
        (config / "plugins" / "Battlestar-Cyrannus").symlink_to(args.repo)
        (fixtures / "scenario.txt").write_text(scenario, encoding="ascii")
        help_data = (args.resources / "data/_ui/help.txt").read_text().splitlines()
        prefs = [f'"help: {line.split(chr(34))[1]}" 1' for line in help_data if line.startswith('help "')]
        (config / "preferences.txt").write_text("\n".join(prefs) + "\n")
        if not launch(args, config, case):
            return False
        if case not in {"occupation", "contained"}:
            return True
        snapshot = (config / "saves" / "a b.txt").read_text()
        changes = snapshot.partition("\nchanges\n")[2].partition("\neconomy\n")[0]
        (args.out / f"{case}_save.txt").write_text(changes)
        if 'event "BSG ZK Corridor Attack"' not in changes:
            return False
        if case == "occupation":
            return True
        if 'event "BSG ZK Expedition Contained"' not in changes:
            return False
        reload = ('test "ZK reload"\n\tstatus active\n\tsequence\n' + key("l") + key("l")
                  + check('has "bsg zhakor rebuilding"', 'has "flagship planet government: BSG Free Berths"',
                          'not "bsg zhakor aperture open"', 'not "bsg undertow invasion active"')
                  + step('debug "ZK_OK_reload"'))
        (fixtures / "reload.txt").write_text(reload, encoding="ascii")
        return launch(args, config, "reload")


def main():
    scenarios = cases()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine", type=lambda value: Path(value).absolute())
    parser.add_argument("resources", type=lambda value: Path(value).resolve())
    parser.add_argument("--repo", type=lambda value: Path(value).resolve(), default=Path(__file__).resolve().parents[2])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--case", choices=scenarios, action="append")
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    selected = args.case or [name for name in scenarios if not name.startswith("janus_")]
    success = True
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        jobs = {case: pool.submit(run, case, scenarios[case], args) for case in selected}
        for case, job in jobs.items():
            try:
                passed = job.result()
            except (FileNotFoundError, subprocess.TimeoutExpired):
                passed = False
            print(f"{case} {'OK' if passed else 'FAIL'}", flush=True)
            success &= passed
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
