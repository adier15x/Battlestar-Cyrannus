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

def instruction(kind, value=None):
    return f"\t\t{kind}\n" + (f"\t\t\t{value}\n" if value else "")


def assert_conditions(*conditions):
    return instruction("assert") + "".join(f"\t\t\t{x}\n" for x in conditions)


def save(faction, conditions, permits, credits):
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
    return f'''test-data "Wayfarer Expansion Pilot"
	category savegame
	contents
		pilot Pruebas Wayfarer
		date 1 1 3014
		system "{HOLLOW}"
		planet "{PORT}"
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
			outfits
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
			system "{HOLLOW}"
			planet "{PORT}"
		account
			credits {credits}
			score 400
{licenses}		conditions
{lines}		visited "{HOLLOW}"
		changes
			planet "{PORT}"
				government "{government}"
			system "{HOLLOW}"
				government "{government}"
				remove fleet
			system "{SERIES[faction][3]}"
				remove fleet
'''


def land(port):
    return (instruction("navigate", f'"travel destination" "{port}"')
            + instruction("apply", '"reputation: BSG Colonial" = 30\n\t\t\t"reputation: BSG Cylon" = 30')
            + instruction('call "WF Land"'))


def reland(port=PORT):
    return instruction('call "Depart"') + land(port)


def jump(system, token):
    return (instruction("navigate", f'travel "{system}"') + instruction("input", "command jump")
            + instruction("apply", '"wf test steps" = 0') + instruction(f'label "{token}"')
            + instruction("apply", '"wf test steps" += 1') + instruction(f'branch "{token}"',
                f'not "flagship system: {system}"\n\t\t\t"wf test steps" < 160')
            + assert_conditions(f'has "flagship system: {system}"'))


def fixture(case, faction):
    title, basic, advanced, supplier, supplier_port, order = SERIES[faction]
    permits = []
    conditions = {}
    budget = 14000000
    branch = instruction('call "Load First Savegame"')
    if case == "unclaimed":
        conditions.update({f"bsg wayfarer owner {faction}": 0, "bsg wayfarer claimed": 0})
        branch += reland() + assert_conditions(f'not "{PRE}next settlement"', f'not "{PRE}naval project"')
    elif case in {"deposit", "withdraw", "fund-supplies", "doctrine"}:
        conditions.update({f"bsg wing {faction} assigned": 1, f"bsg wayfarer {faction} security ready": 1,
                           "bsg logistics wayfarer stores": 1})
        branch += reland()
        branch += instruction("apply", f'"reputation: BSG {title}" = 20')
        branch += instruction("input", "key p") + instruction("input", "key 4")
        if case == "doctrine":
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
    elif case == "industry":
        conditions.update({f"bsg wayfarer {faction} dock ready": 0,
                           f"bsg wayfarer {faction} workshop ready": 1})
        ident = f"BSG Wayfarer Ops Industry Shield {faction}"
        branch += (reland() + instruction("input", "key j")
                   + instruction("input", "key a") + instruction("input", "key Return"))
        branch += assert_conditions(f'has "{ident}: active"', f'has "{PRE}industry busy"',
                                    f'credits == {budget - 21700}')
        branch += instruction("input", "key d") + instruction('call "Depart"')
        branch += jump(supplier, "industry supplier") + land(supplier_port) + instruction("input", "key Return")
        branch += instruction('call "Depart"') + jump(HOLLOW, "to workshop") + land(PORT)
        branch += instruction("input", "key Return") + assert_conditions(f'has "{ident}: done"',
                    '"outfit (all): BSG Light Shield Warhead" == 24', f'not "{PRE}industry busy"',
                    '"bsg logistics wayfarer stores" == 1')
    elif case in {"offer", "order", "abort", "no-money", "occupied"}:
        if case == "no-money":
            budget = 1000
        elif case == "occupied":
            conditions[PRE+"naval project"] = order
        branch += reland()
        if case in OFFER_CASES:
            branch += instruction('call "Save To Default Snapshot"')
            branch += assert_conditions(f'not "BSG Wayfarer Ops Order {order}: active"', f'credits == {budget - 100}')
        else:
            branch += instruction("input", "key j") + instruction("input", "key a")
            branch += instruction("input", "key Return") + assert_conditions(f'has "BSG Wayfarer Ops Order {order}: active"',
                       f'"{PRE}naval project" == {order}', f'credits == {budget - 2560100}')
            if case == "abort":
                branch += (instruction("input", "key Right") + instruction("input", "key a\n\t\t\t\tshift")
                           + instruction("input", "key Return")
                           + assert_conditions(f'has "BSG Wayfarer Ops Order {order}: aborted"',
                                f'not "{PRE}naval project"', f'credits == {budget - 512100}'))
            else:
                branch += instruction('debug "WF_ORDER_ACCEPTED"')
                branch += instruction("input", "key d") + instruction('call "Depart"')
                branch += jump(supplier, "to supplier") + land(supplier_port) + instruction("input", "key Return")
                branch += instruction('debug "WF_SUPPLIER_REACHED"')
                branch += instruction('call "Depart"') + jump(HOLLOW, "to yard") + land(PORT)
                branch += instruction("input", "key Return") + assert_conditions(
                    f'has "BSG Wayfarer Ops Order {order}: done"', f'"{PRE}naval release" == "days since epoch" + 4',
                    f'not "ship model (all): {basic}"', f'credits <= {budget - 2560000}',
                    f'credits >= {budget - 2560000 - 1000}')
    else:
        raise ValueError(case)
    return save(faction, conditions, permits, budget) + f'''\ntest "WF Land"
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
         "offer", "order", "abort", "no-money", "occupied", "industry"}
OFFER_CASES = {"offer", "no-money", "occupied"}
BOARD_CASES = {"order", "abort", "industry"}


def isolate_board(destination, case, faction):
    """Deja a la vista un único contrato para que el teclado pueda seleccionarlo."""
    target = (f"BSG Wayfarer Ops Industry Shield {faction}" if case == "industry" else
              f"BSG Wayfarer Ops Order {SERIES[faction][5]}")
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
            if name and name[1] != target and re.search(r'^\t"?job"?[ \t]*$', node, re.M):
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
        if case in BOARD_CASES:
            isolate_board(installation, case, faction)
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
        if case in {"deposit", "withdraw", "fund-supplies", "doctrine"}:
            command.append("--debug")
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
