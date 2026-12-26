#!/usr/bin/env python3
"""Pruebas dirigidas de combate, tienda y hangares en Endless Sky 0.11.4."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

PORT = """planet "CE Range Port"
	landscape "land/desert0"
	description "Range port."
	port
		services all
		recharges all

system "CE Range"
	pos 52960 53140
	habitable 1000
	government Republic
	object "CE Range Port"
		sprite "planet/earth"
		distance 800
		period 500

government "CE Blue"
	"attitude toward"
		"CE Red" -1

government "CE Red"
	"attitude toward"
		"CE Blue" -1
"""

START_AND_DEPART = """		input
			key n
		input
			key up
		input
			key s
		assert
			has "CE range pilot"
		input
			key a
		input
			key Tab
		input
			key b
		input
			key Return
		input
			key Return
"""

# El escudo se recupera entre impactos ligeros. La lanza y la extractora
# superan las 165 unidades de un solo golpe con el equipo de fábrica.
TARGET = """ship "Blanco de prueba"
	sprite "ship/shuttle"
	attributes
		category "Transport"
		"mass" 200
		"drag" 4
		"shields" 165
		"shield generation" 12
		"hull" 10
		"hull repair rate" 3
		"energy generation" 50
		"energy capacity" 500
		"required crew" 1
		"bunks" 1
		"heat dissipation" 1
"""
UNDERTOW = ("Echo", "Husk", "Maw")

ASSAYS = (
    *((model, f"Undertow {model}", "Blanco de prueba") for model in UNDERTOW),
    ("interceptors", "Colonial Viper", "Cylon Raider"),
    ("escorts", "Colonial Glaive", "Cylon Liche"),
    ("line", "Colonial Vanir", "Cylon Hel"),
    ("capitals", "Colonial Battlestar", "Cylon Basestar"),
    ("electronic", "CE Rhino Pulse", "Cylon Heavy Raider"),
)
PULSE = """ship "Colonial Rhino" "CE Rhino Pulse"
	outfits
		"BSG Compact Reactor"
		"A120 Atomic Thruster"
		"A125 Atomic Steering"
		"Small Heat Shunt" 2
		Hyperdrive
		"Tornado Light Autocannon" 3
		"BSG Colonial Proyector de Impulsos"
"""


def starting(ship_lines):
    return """start "ce_combat_fixture"
	name "Combat Evolution Fixture"
	description "Isolated integration fixture."
	thumbnail "land/desert0"
	date 16 11 3013
	system "CE Range"
	planet "CE Range Port"
	account
		credits 10000000
	set "CE range pilot"
	set "bsg start test"
	conversation
		"Range pilot."
		name
		"Range ready."
			accept
""" + "".join(f'	ship "{name}"\n' for name in ship_lines)


def duel(left, right, name):
    scenario = PORT + starting(["Star Barge"]) + PULSE + f"""
mission "CE Trial"
	name "Cease fire after a disable"
	landing
	source "CE Range Port"
	destination "CE Range Port"
	on offer
		conversation
			"Begin tracking the range."
				accept
	npc
		government "CE Blue"
		personality heroic staying vindictive
		ship "{left}"
		on disable
			set "CE blue disabled"
	npc
		government "CE Red"
		personality heroic staying vindictive
		ship "{right}"
		on disable
			set "CE red disabled"
	to complete
		never

test "CE {name}"
	status active
	sequence
{START_AND_DEPART}		input
			key Return
		assert
			"CE Trial: active" == 1
		input
			key d
"""
    if name in UNDERTOW:
        return scenario + f"""		label "watch"
		apply
			"CE attempts" ++
		branch "watch"
			not "CE red disabled"
			"CE attempts" < 1500
		assert
			has "CE red disabled"
		debug "CE_COMBAT_{name}_BLUE"

{TARGET}"""
    return scenario + f"""		label "watch"
		branch "blue"
			has "CE blue disabled"
		branch "red"
			has "CE red disabled"
		branch "watch"
			"CE Trial: active" == 1
		label "blue"
		assert
			has "CE blue disabled"
		debug "CE_COMBAT_{name}_RED"
		branch "done"
			has "CE blue disabled"
		label "red"
		assert
			has "CE red disabled"
		debug "CE_COMBAT_{name}_BLUE"
		label "done"
"""


def carrier():
    return PORT + starting(["Colonial Battlestar", "Viper Mk II", "Colonial Raptor (Embarcado)"]) + f"""
test "CE carrier"
	status active
	sequence
{START_AND_DEPART}		assert
			"flagship model: Colonial Battlestar" == 1
			"flagship bays: Fighter" == 16
			"ships: Fighter" == 2
		input
			key d
		label "departing"
		branch "departing"
			"flagship landed" == 1
		assert
			"flagship bays free: Fighter" == 14
		input
			command deploy
		label "launches"
		branch "launches"
			"flagship bays free: Fighter" < 16
		assert
			"ships: Fighter" == 2
		input
			command deploy
		label "recovers"
		branch "recovers"
			"flagship bays free: Fighter" > 14
		assert
			"flagship bays free: Fighter" == 14
			"ships: Fighter" == 2
		debug "CE_CARRIER_LAUNCH_RECALL_OK"
"""


def shops(repo):
    # Preserve the historical EW02 test and use revised expected values in the new suite.
    original = (repo / "docs/electronic_warfare/02_implementacion/pruebas/tienda.txt").read_text()
    return (original.replace('"flagship attribute: cargo scan power" == 6000', '"flagship attribute: cargo scan power" == 9000')
            .replace('"flagship attribute: outfit scan power" == 6000', '"flagship attribute: outfit scan power" == 19000')
            .replace('"flagship attribute: outfit scan power" == 9000', '"flagship attribute: outfit scan power" == 28000')
            .replace('"flagship attribute: ion protection" == 280', '"flagship attribute: ion protection" == 320'))


def run(test, fixture, repo, engine, resources, source, output, graphical=False):
    with TemporaryDirectory(prefix="combat-evolution-native-") as directory:
        config = Path(directory)
        plugin = config / "plugins" / "zz_CombatEvolutionTests" / "data"
        plugin.mkdir(parents=True)
        (config / "plugins" / "Battlestar-Cyrannus").symlink_to(repo, target_is_directory=True)
        (plugin / "combat_test.txt").write_text(fixture)
        shutil.copyfile(source / "tests/integration/config/preferences.txt", config / "preferences.txt")
        env = {**os.environ, "SDL_VIDEODRIVER": "offscreen", "ALSOFT_DRIVERS": "null",
               "LIBGL_ALWAYS_SOFTWARE": "1", "XDG_CACHE_HOME": str(config / "cache")}
        cmd = [str(engine), "-r", str(resources), "-c", str(config), "--test", test]
        if test in {f"CE {model}" for model in UNDERTOW}:
            cmd.extend(["--rng-seed", "42", "--tq-threads", "2"])
        if graphical:
            cmd.append("--debug")
        with output.open("w", encoding="utf-8") as results:
            subprocess.run(cmd, stdout=results, stderr=subprocess.STDOUT, env=env, timeout=115, check=True)
        for line in output.read_text().splitlines():
            if line.startswith("CE_"):
                print(line, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--resources", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("case", choices=[a[0] for a in ASSAYS] + ["carrier", "shop", "legacy", "license"])
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    repo = args.repo.resolve()
    graphical = args.case in ("shop", "legacy", "license")
    if graphical:
        name = {"shop": "EW02 Buy Swap Sell", "legacy": "EW02 Legacy Save", "license": "EW02 License"}[args.case]
        fixture = shops(repo)
    elif args.case == "carrier":
        name, fixture = "CE carrier", carrier()
    else:
        label, left, right = next(case for case in ASSAYS if case[0] == args.case)
        name, fixture = f"CE {label}", duel(left, right, label)
    run(name, fixture, repo, args.engine, args.resources, args.source, args.out / f"{args.case}.log", graphical)
    print(f"{name}: OK", flush=True)


if __name__ == "__main__":
    main()
