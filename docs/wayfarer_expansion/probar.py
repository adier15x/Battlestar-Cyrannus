#!/usr/bin/env python3
"""Ensayos dirigidos con la AppImage oficial de Endless Sky 0.11.4."""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

REPO = Path(__file__).resolve().parents[2]
PORT = "Wayfarer Anchorage"
HOLLOW = "Wayfarer Hollow"
PRE = "bsg wayfarer ops "
SERIES = {
    "colonial": ("Colonial", "Colonial Raptor", "Colonial Glaive (Advanced)", "Asterion Rim", "Asterion Rim Anchorage", 1),
    "cylon": ("Cylon", "Cylon Heavy Raider", "Cylon Spectre (Advanced)", "Cinder Gate", "Cinder Repair Platform", 3),
}
ASH_ROUTE = ("Cylon Foundry", "Vector Quarry", "Ash Refinery")
MERCY_ROUTE = ("Cinder Gate", "Umbral de Hera", "Needle Crossing", "Mercy Reach")
HQ = {
    "colonial": ("Caprica (BSG)", ("Picon (BSG)", "Armisticio", "Forgewater", "Ragnar Belt", "Asterion Rim")),
    "cylon": ("Cylon Bastion", ()),
}

def instruction(kind, value=None):
    return f"\t\t{kind}\n" + (f"\t\t\t{value}\n" if value else "")


def assert_conditions(*conditions):
    return instruction("assert") + "".join(f"\t\t\t{x}\n" for x in conditions)


def save(faction, conditions, permits, credits, visited, route, scanner_test, start):
    title = SERIES[faction][0]
    government = f"BSG {title}" if conditions.get("bsg wayfarer claimed", 1) else "BSG Wayfarer Custodian"
    definitions = {
        f"bsg wayfarer owner {faction}": 1,
        "bsg wayfarer claimed": 1,
        f"bsg start {faction}": 1,
        "bsg logistics initialized": 1,
        "bsg logistics wayfarer development": 2,
        "bsg logistics wayfarer stores": 2,
        f"bsg wayfarer {faction} dock ready": 1,
        "bsg31 cartography migrated": 1,
        **conditions,
    }
    lines = "".join(f'\t\t\t"{k}" {v}\n' for k, v in definitions.items())
    licenses = '\t\tlicenses\n' + "".join(f'\t\t\t"{x}"\n' for x in permits) if permits else ''
    known_ports = "".join(f'\t\t"visited planet" "{port}"\n' for port in visited)
    quiet_systems = "".join(f'\t\t\tsystem "{system}"\n\t\t\t\tremove fleet\n' for system in route)
    # Aísla la detección y el evento de escaneo del tiempo de aproximación al remolcador.
    scanner = ('\t\t\t\t"cargo scan power" 1000000\n'
               '\t\t\t\t"cargo scan efficiency" 1000000\n') if scanner_test else ""
    start_system, start_port = start
    return f'''test-data "Wayfarer Expansion Pilot"
	category savegame
	contents
		pilot Pruebas Wayfarer
		date 1 1 3014
		system "{start_system}"
		planet "{start_port}"
		clearance
		reputation with
			"BSG Colonial" 30
			"BSG Cylon" 30
		ship "Star Barge"
			name "Transporte de pruebas"
			sprite "ship/star barge"
			attributes
				category "Light Freighter"
				cost 190000
				mass 80
				bunks 20
				"cargo space" 82
				drag 2.1
				"engine capacity" 250
				"energy capacity" 1000
				"fuel capacity" 2500
				"heat dissipation" .8
				hull 12000
				"outfit space" 680
				"required crew" 2
				shields 6000
{scanner}			outfits
				Hyperdrive
				"A250 Atomic Thruster"
				"A255 Atomic Steering"
				"BSG Compact Reactor"
				"Small Heat Shunt" 2
				"Cargo Scanner"
			crew 2
			fuel 2500
			shields 6000
			hull 12000
			system "{start_system}"
			planet "{start_port}"
		account
			credits {credits}
			score 400
{licenses}		conditions
{lines}		visited "{start_system}"
{known_ports}		changes
			planet "{PORT}"
				government "{government}"
			system "{HOLLOW}"
				government "{government}"
				remove fleet
{quiet_systems}
'''


def land(port, cylon_reputation=30):
    return (instruction("navigate", f'"travel destination" "{port}"')
            + instruction("apply", f'"reputation: BSG Colonial" = 30\n\t\t\t"reputation: BSG Cylon" = {cylon_reputation}')
            + instruction('call "WF Land"'))


def reland(port=PORT):
    return instruction('call "Depart"') + land(port)


def close_bulletin():
    return instruction("input", "key 6") + instruction("input", "key Return")


def open_board():
    # El boletín de Cirano se abre sobre el tablón y hay que cerrarlo antes de aceptar.
    return instruction("input", "key j") + close_bulletin()


def accept_job(other_system=False):
    selection = instruction("input", "key Down") if other_system else ""
    return open_board() + selection + instruction("input", "key a") + instruction("input", "key Return")


def abort_job():
    return (instruction("input", "key Right") + instruction("input", "key a\n\t\t\t\tshift")
            + instruction("input", "key Return"))


def jump(system, token, fleet=False):
    travel_command = '"fleet jump"' if fleet else "jump"
    return (instruction("navigate", f'travel "{system}"') + instruction("input", f"command {travel_command}")
            + instruction("apply", '"wf test steps" = 0') + instruction(f'label "{token}"')
            + instruction("apply", '"wf test steps" += 1') + instruction(f'branch "{token}"',
                f'not "flagship system: {system}"\n\t\t\t"wf test steps" < 160')
            + assert_conditions(f'has "flagship system: {system}"'))


def fly_route(systems, label, fleet=False):
    return "".join(jump(system, f"{label} {i}", fleet) for i, system in enumerate(systems))


def supplier_round_trip(system, port):
    return (instruction("input", "key d") + instruction('call "Depart"')
            + jump(system, "to supplier") + land(port) + instruction("input", "key Return")
            + instruction('call "Depart"') + jump(HOLLOW, "return to Wayfarer") + land(PORT)
            + instruction("input", "key Return"))


def fixture(case, faction):
    title, basic, advanced, supplier, supplier_port, order = SERIES[faction]
    permits = []
    conditions = {}
    visited = ()
    route = (supplier,)
    start = (HOLLOW, PORT)
    budget = 14000000
    branch = instruction('call "Load First Savegame"')
    if case == "unclaimed":
        conditions.update({f"bsg wayfarer owner {faction}": 0, "bsg wayfarer claimed": 0})
        branch += reland() + assert_conditions(f'not "{PRE}next settlement"', f'not "{PRE}naval project"')
    elif case in {"repair", "recovery", "recovery-abort"}:
        command_port, route_to_wayfarer = HQ[faction]
        start = ("Caprica (BSG)" if faction == "colonial" else "Sector Cylon", command_port)
        route = (start[0], *route_to_wayfarer)
        conditions[f"bsg wing {faction} assigned"] = 1
        if case == "repair":
            ident = f"BSG {title} Wayfarer Repair"
            conditions.update({"bsg wayfarer damaged": 1, PRE+"naval project": order, PRE+"naval release": 2000000})
        else:
            ident = f"BSG {title} Wayfarer 01 Recovery"
            conditions.update({f"BSG {title} Development 07: done": 1,
                               f"bsg {faction} military promotion 5": 1,
                               f"bsg wayfarer owner {faction}": 0, "bsg wayfarer claimed": 0})
        branch += reland(command_port) + instruction("input", "key 1") + instruction("input", "key Return")
        branch += assert_conditions(f'has "{ident}: active"', f'has "bsg wing {faction} deployed"')
        if case == "repair":
            branch += instruction('call "Depart"') + fly_route((*route_to_wayfarer, HOLLOW), "convoy", fleet=True)
            branch += land(PORT) + instruction("input", "key Return")
            branch += assert_conditions(f'has "{ident}: done"', 'not "bsg wayfarer damaged"',
                        f'has "bsg wayfarer {faction} repaired"', f'not "bsg wing {faction} deployed"',
                        f'has "bsg wayfarer {faction} dock ready"', f'"{PRE}naval project" == {order}')
        elif case == "recovery-abort":
            branch += assert_conditions('has "bsg wayfarer recovery busy"')
            branch += open_board() + abort_job() + assert_conditions(f'has "{ident}: aborted"',
                        f'not "bsg wing {faction} deployed"', 'not "bsg wayfarer recovery busy"')
            branch += instruction("input", "key d") + instruction('call "Depart"')
            branch += jump(route_to_wayfarer[0] if route_to_wayfarer else HOLLOW, "leave command")
            branch += jump(start[0], "return for a new order") + land(command_port)
            branch += instruction("input", "key 1") + instruction("input", "key Return")
            branch += assert_conditions(f'has "{ident}: active"', 'has "bsg wayfarer recovery busy"',
                        'not "bsg wayfarer claimed"', f'not "{PRE}next settlement"')
        else:
            branch += instruction('call "Depart"') + fly_route((*route_to_wayfarer, HOLLOW), "to recorder")
            branch += instruction("input", "command board")
            branch += instruction("apply", '"wf board wait" = 0') + instruction("label boarding")
            branch += instruction("apply", '"wf board wait" += 1') + instruction("branch boarding", '"wf board wait" < 120')
            branch += instruction("input", "key d")  # Sale del panel de abordaje sin tomar equipo.
            branch += fly_route((*reversed(route_to_wayfarer), start[0]), "with recorder") + land(command_port)
            branch += instruction("input", "key Return") + assert_conditions(f'has "{ident}: done"',
                        f'not "bsg wing {faction} deployed"', 'not "bsg wayfarer recovery busy"',
                        'has "bsg wayfarer claimed"', f'has "bsg wayfarer owner {faction}"')
    elif case == "defense-abort":
        ident = f"BSG {title} Wayfarer Defense"
        conditions.update({f"bsg wing {faction} assigned": 1, f"bsg wayfarer {faction} threat": 1,
                           f"bsg wayfarer {faction} security ready": 1, PRE+"naval project": order})
        branch += reland() + instruction("input", "key 1") + instruction("input", "key Return")
        branch += assert_conditions(f'has "{ident}: active"', f'has "bsg wing {faction} deployed"')
        branch += open_board() + abort_job() + assert_conditions(f'has "{ident}: aborted"',
                    f'not "bsg wing {faction} deployed"', f'has "bsg wayfarer {faction} defense resolved"',
                    'has "bsg wayfarer damaged"', f'has "bsg wayfarer {faction} dock ready"',
                    f'"{PRE}naval project" == {order}')
    elif case == "meridian":
        conditions.update({f"bsg wing {faction} assigned": 1, f"bsg meridian {faction} started": 1,
                           PRE+"naval project": order, PRE+"naval release": 2000000})
        branch += reland() + instruction("input", "key 2") + instruction("input", "key Return")
        branch += assert_conditions(f'has "bsg meridian {faction} allocated"',
                    f'has "bsg meridian {faction} priority hangars"', f'"{PRE}naval project" == {order}')
    elif case in {"deposit", "withdraw", "fund-supplies", "doctrine", "cancel-build"}:
        conditions.update({f"bsg wing {faction} assigned": 1, f"bsg wayfarer {faction} security ready": 1,
                           "bsg logistics wayfarer stores": 1})
        if case == "cancel-build":
            conditions.update({PRE+"naval project": order, PRE+"naval release": 2000000})
        branch += reland()
        branch += instruction("apply", f'"reputation: BSG {title}" = 20')
        branch += instruction("input", "key p") + instruction("input", "key 4")
        if case == "cancel-build":
            branch += instruction("input", "key 3") + instruction("input", "key 1")
            branch += assert_conditions(f'not "{PRE}naval project"', f'not "{PRE}naval release"',
                                        f'credits == {budget - 100 + 1536000}', f'not "ship model (all): {basic}"')
        elif case == "doctrine":
            branch += instruction("input", "key 2") + instruction("input", "key 2")
            branch += assert_conditions(f'"{PRE}doctrine" == 1')
        else:
            branch += instruction("input", "key 1") + instruction("input", "key 1")
            branch += assert_conditions(f'"{PRE}treasury" == 50000', f'credits == {budget - 50100}')
            if case == "withdraw":
                branch += instruction("input", "key 2")
                branch += assert_conditions(f'not "{PRE}treasury"', f'credits == {budget - 100}')
            if case == "fund-supplies":
                branch += instruction("input", "key 3")
                branch += assert_conditions(f'not "{PRE}treasury"', '"bsg logistics wayfarer stores" == 2')
    elif case in {"profit", "halt", "ceiling", "long-absence", "new-ledger"}:
        conditions.update({f"bsg wayfarer {faction} workshop ready": 1, PRE+"next settlement": 1,
                           PRE+"treasury": 200000})
        treasury = 230000
        if case == "halt":
            conditions["bsg wayfarer damaged"] = 1
            treasury = 200000
        elif case == "ceiling":
            conditions[PRE+"treasury"] = treasury = 240000
        elif case == "new-ledger":
            conditions.pop(PRE+"next settlement")
            conditions.pop(PRE+"treasury")
            treasury = 0
        elif case == "long-absence":
            conditions[PRE+"treasury"] = 0
            treasury = 30000
        branch += reland() + assert_conditions(f'"{PRE}treasury" == {treasury}',
                    f'"{PRE}next settlement" == "days since epoch" + 7', f'credits == {budget - 100}')
        branch += reland() + assert_conditions(f'"{PRE}treasury" == {treasury}')
    elif case in {"pickup", "advance-pickup", "locked", "damaged-pickup", "not-due"}:
        chosen = advanced if case in {"advance-pickup", "locked"} else basic
        conditions.update({PRE+"naval project": order + (chosen == advanced), PRE+"naval release": 1})
        if case == "advance-pickup":
            permits = [f"BSG {title} Modernizacion de escolta", f"BSG {title} Certificacion de escolta especial"]
            conditions[f"bsg wayfarer {faction} lab ready"] = 1
        if case == "locked":
            conditions[f"bsg wayfarer {faction} lab ready"] = 1
        if case == "damaged-pickup":
            conditions["bsg wayfarer damaged"] = 1
        if case == "not-due":
            conditions[PRE+"naval release"] = 2000000
        branch += reland()
        if case in {"locked", "damaged-pickup", "not-due"}:
            branch += assert_conditions(f'not "ship model (all): {chosen}"', f'has "{PRE}naval project"')
        else:
            branch += assert_conditions(f'"ship model (all): {chosen}" == 1', f'not "{PRE}naval project"',
                                        f'not "{PRE}naval release"', f'credits == {budget - 100}')
            branch += instruction('call "Open Menu"') + instruction('call "Load First Savegame"')
            branch += reland() + assert_conditions(f'"ship model (all): {chosen}" == 1', f'not "{PRE}naval project"')
    elif case in {"industry", "scanner"}:
        conditions.update({f"bsg wayfarer {faction} dock ready": 0,
                           f"bsg wayfarer {faction} workshop ready": 1})
        if case == "scanner":
            conditions.update({f"bsg wayfarer {faction} lab ready": 1, PRE+"dradis calibrated": 1})
        ident = board_mission(case, faction)
        price, outfit, count = (21600, "BSG Light Shield Warhead", 24) if case == "industry" else (
            78000, "BSG Industrial Espectrometro de manifiestos Aduana", 1)
        branch += reland() + accept_job()
        branch += assert_conditions(f'has "{ident}: active"', f'has "{PRE}industry busy"',
                                    f'credits == {budget - 100 - price}')
        branch += supplier_round_trip(supplier, supplier_port) + assert_conditions(f'has "{ident}: done"',
                    f'"outfit (all): {outfit}" == {count}', f'not "{PRE}industry busy"',
                    '"bsg logistics wayfarer stores" == 1', f'has "{PRE}industry cooldown"')
    elif case == "recon":
        conditions[f"bsg wayfarer {faction} lab ready"] = 1
        ident = board_mission(case, faction)
        branch += reland() + accept_job() + assert_conditions(f'has "{ident}: active"', f'has "{PRE}recon busy"')
        branch += instruction("input", "key d") + instruction('call "Depart"') + jump(supplier, "to scan")
        branch += instruction("input", "command target")
        branch += instruction("input", "command scan") * 16
        branch += instruction("input", "key Return")
        branch += jump(HOLLOW, "after scan") + land(PORT) + instruction("input", "key Return")
        branch += assert_conditions(f'has "{ident}: done"', f'not "{PRE}recon busy"', f'has "{PRE}dradis calibrated"',
                                    f'has "{PRE}recon cooldown"', f'credits > {budget + 41000}')
    elif case in {"refinery", "evacuation"}:
        is_refinery = case == "refinery"
        port = "Ash Refinery Anchorage" if is_refinery else "Port Mercy"
        visited = (port,)
        route = ASH_ROUTE if is_refinery else MERCY_ROUTE
        conditions["bsg logistics wayfarer stores"] = 1
        ident = board_mission(case, faction)
        state = "refinery" if is_refinery else "rescue"
        branch += reland() + accept_job(other_system=not is_refinery)
        branch += assert_conditions(f'has "{ident}: active"', f'has "{PRE}{state} busy"')
        branch += instruction("input", "key d") + instruction('call "Depart"')
        branch += fly_route(route, "outbound") + land(port, -50 if is_refinery and faction == "colonial" else 30)
        if is_refinery:
            if faction == "cylon":
                # En Ash se ofrece la misión anterior «La escoria que vuelve».
                branch += instruction("input", "key 2") + instruction("input", "key Return")
            branch += instruction('call "Depart"')
            branch += fly_route((*route[-2::-1], HOLLOW), "return") + land(PORT)
        branch += instruction("input", "key Return") + assert_conditions(
            f'has "{ident}: done"', f'not "{PRE}{state} busy"', f'has "{PRE}{state} cooldown"',
            f'"bsg logistics wayfarer stores" == {2 if is_refinery else 1}', f'credits > {budget + 59000}')
    elif case in {"offer", "order", "advanced-order", "abort", "no-money", "occupied"}:
        if case == "advanced-order":
            order += 1
            conditions[f"bsg wayfarer {faction} lab ready"] = 1
            permits = [f"BSG {title} Modernizacion de escolta", f"BSG {title} Certificacion de escolta especial"]
        price, delay, model = (11850000, 8, advanced) if case == "advanced-order" else (2560000, 4, basic)
        if case == "no-money":
            budget = 1000
        elif case == "occupied":
            conditions[PRE+"naval project"] = order
        branch += reland()
        if case in OFFER_CASES:
            branch += instruction('call "Save To Default Snapshot"')
            branch += assert_conditions(f'not "BSG Wayfarer Ops Order {order}: active"', f'credits == {budget - 100}')
        else:
            branch += accept_job() + assert_conditions(f'has "BSG Wayfarer Ops Order {order}: active"',
                       f'"{PRE}naval project" == {order}', f'credits == {budget - price - 100}')
            if case == "abort":
                branch += abort_job() + assert_conditions(f'has "BSG Wayfarer Ops Order {order}: aborted"',
                                f'not "{PRE}naval project"', f'credits == {budget - 512100}')
            else:
                branch += supplier_round_trip(supplier, supplier_port) + assert_conditions(
                    f'has "BSG Wayfarer Ops Order {order}: done"', f'"{PRE}naval release" == "days since epoch" + {delay}',
                    f'not "ship model (all): {model}"', f'credits <= {budget - price}',
                    f'credits >= {budget - price - 1000}')
                branch += reland() + assert_conditions(f'not "ship model (all): {model}"', f'has "{PRE}naval project"')
                branch += reland() * (delay - 1) + assert_conditions(f'"ship model (all): {model}" == 1',
                                        f'not "{PRE}naval project"', f'not "{PRE}naval release"')
                branch += reland() + assert_conditions(f'"ship model (all): {model}" == 1')
    else:
        raise ValueError(case)
    return save(faction, conditions, permits, budget, visited, route, case == "recon", start) + f'''\ntest "WF Land"
	status partial
	sequence
		input
			command land
		apply
			"wf test landing" = 0
		label approaching
		apply
			"wf test landing" += 1
		branch approaching
			not "flagship landed"
			"wf test landing" < 160
		assert
			has "flagship landed"

test "Wayfarer Expansion"
	status active
	sequence
		inject "Wayfarer Expansion Pilot"
{branch}		debug "WF_PASS_{case}_{faction}"
'''


CASES = {"unclaimed", "profit", "halt", "ceiling", "long-absence", "new-ledger", "deposit", "withdraw",
         "fund-supplies", "doctrine", "pickup", "advance-pickup", "locked", "damaged-pickup", "not-due",
         "offer", "order", "advanced-order", "abort", "cancel-build", "no-money", "occupied", "industry",
         "scanner", "recon", "refinery", "evacuation", "defense-abort", "repair", "recovery", "recovery-abort", "meridian"}
OFFER_CASES = {"offer", "no-money", "occupied"}
BOARD_CASES = {"order", "advanced-order", "abort", "industry", "scanner", "recon", "refinery", "evacuation"}
RECOVERY_CASES = {"recovery", "recovery-abort"}


def board_mission(case, faction):
    if case in {"industry", "scanner"}:
        product = "Shield" if case == "industry" else "Scanner"
        return f"BSG Wayfarer Ops Industry {product} {faction}"
    if case == "recon":
        return f"BSG Wayfarer Ops Recon {faction}"
    if case in {"refinery", "evacuation"}:
        return f"BSG Wayfarer Ops {case.title()}"
    return f"BSG Wayfarer Ops Order {SERIES[faction][5] + (case == 'advanced-order')}"


def isolate_offer(destination, case, faction):
    """Desactiva ofertas competidoras sin tocar la misión que se prueba."""
    if case in RECOVERY_CASES:
        target = f"BSG {SERIES[faction][0]} Wayfarer 01 Recovery"
        competing_location = "landing"
    else:
        target = board_mission(case, faction)
        competing_location = "job"
    destination.mkdir()
    for folder in ("images", "sounds"):
        path = REPO / folder
        if path.is_dir():
            (destination / folder).symlink_to(path, target_is_directory=True)
    if (REPO / "plugin.txt").is_file():
        (destination / "plugin.txt").symlink_to(REPO / "plugin.txt")
    for source in sorted((REPO / "data").rglob("*.txt")):
        target_file = destination / source.relative_to(REPO)
        target_file.parent.mkdir(parents=True, exist_ok=True)
        nodes = re.split(r'(?=^\S)', source.read_text(encoding="utf-8"), flags=re.M)
        for index, node in enumerate(nodes):
            name = re.match(r'^"?mission"? "([^"\n]+)"', node)
            if (name and name[1] != target
                    and re.search(rf'^\t"?{competing_location}"?[ \t]*$', node, re.M)
                    and not re.search(r'^\t"?invisible"?[ \t]*$', node, re.M)):
                nodes[index] = f'mission "{name[1]}"\n\tinvisible\n\tto offer\n\t\tnever\n\n'
        target_file.write_text("".join(nodes), encoding="utf-8")


def execute(case, faction, args):
    root = args.out / f"{case}-{faction}"
    root.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="wayfarer-") as temp:
        config = Path(temp)
        plugin = config / "plugins/zz_WayfarerTest/data"
        plugin.mkdir(parents=True)
        installation = config / "plugins/Battlestar-Cyrannus"
        if case in BOARD_CASES | RECOVERY_CASES:
            isolate_offer(installation, case, faction)
        else:
            installation.symlink_to(REPO, target_is_directory=True)
        fixtures = args.source / "tests/integration/config"
        (plugin / "fixture.txt").write_text(fixture(case, faction), encoding="utf-8")
        shutil.copyfile(fixtures / "plugins/integration-tests/data/tests/tests_common.txt", plugin / "common.txt")
        shutil.copyfile(fixtures / "preferences.txt", config / "preferences.txt")
        env = {**os.environ, "SDL_VIDEODRIVER": "offscreen", "ALSOFT_DRIVERS": "null", "LIBGL_ALWAYS_SOFTWARE": "1",
               "XDG_CACHE_HOME": str(config / "cache")}
        command = [args.engine, "-r", args.resources, "-c", config, "--tq-threads", "2", "--rng-seed", "42",
                   "--test", "Wayfarer Expansion"]
        text = root / "motor.log"
        try:
            with text.open("w", encoding="utf-8") as f:
                result = subprocess.run(command, env=env, stdout=f, stderr=subprocess.STDOUT, timeout=180)
            passed = result.returncode == 0 and f"WF_PASS_{case}_{faction}" in text.read_text(encoding="utf-8").splitlines()
            if passed and case in OFFER_CASES:
                expected = f'"available job" "BSG Wayfarer Ops Order {SERIES[faction][5]}"'
                snapshots = [path for path in (config / "saves").glob("*.txt")
                             if re.search(r"~\d{4}-\d{2}-\d{2}\.txt$", path.name)]
                offers = sorted(line for path in snapshots for line in path.read_text(encoding="utf-8").splitlines()
                                if line.startswith('"available job"'))
                passed = len(snapshots) == 1 and ((expected in offers) == (case == "offer"))
                with text.open("a", encoding="utf-8") as f:
                    print(f"Instantáneas: {len(snapshots)}. {expected}: {'presente' if expected in offers else 'ausente'}", file=f)
        except subprocess.TimeoutExpired:
            print(f"BLOCKED {case}/{faction} (tiempo límite)", flush=True)
            return False
        print(f'{"PASS" if passed else "FAIL"} {case}/{faction}', flush=True)
        return passed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for path in ("engine", "resources", "source", "out"):
        parser.add_argument("--" + path, type=lambda p: Path(p).resolve(), required=True)
    parser.add_argument("--faction", choices=tuple(SERIES))
    parser.add_argument("cases", nargs="+", choices=sorted(CASES))
    args = parser.parse_args()
    sides = [args.faction] if args.faction else SERIES
    results = [execute(case, faction, args) for case in args.cases for faction in sides]
    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
