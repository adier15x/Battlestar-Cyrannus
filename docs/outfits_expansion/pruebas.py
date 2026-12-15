#!/usr/bin/env python3
"""Ejecuta pruebas de la expansión con el motor oficial y perfiles desechables."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

SHOP = '''outfitter "OE Fixture Stock"
	"{outfit}"

planet "OE Test Port"
	landscape "land/desert0"
	description "Puerto temporal de verificación."
	port
		services all
		recharges all
	outfitter "OE Fixture Stock"

system "OE Test System"
	pos 53000 53700
	habitable 1000
	government Republic
	object "OE Test Port"
		sprite "planet/earth"
		distance 800
		period 500
'''

RECOVERY_HAZARD = '''
hazard "OE Controlled Hull Damage"
	period 1
	duration 2
	strength 1
	"constant strength"
	"system-wide"
	weapon
		piercing 1
		"hull damage" .12
		"disabled damage" .001
'''

SAVE = '''
test-data "OE Pilot"
	category savegame
	contents
		pilot OE Fixture
		date 1 1 3014
		system "OE Test System"
{port}		clearance
		set "bsg start test"
		ship "Star Barge"
			name "Banco de pruebas"
			sprite "ship/star barge"
			attributes
				category "Light Freighter"
				cost 190000
				mass 70
				bunks 4
				"cargo space" 48
				drag 2.1
				"engine capacity" 40
				"energy capacity" 900
				"fuel capacity" {capacity}
				"heat dissipation" .8
				hull 1000
				"outfit space" 100
				"required crew" 2
				shields 600
				"bsg computer capacity" 2
				"bsg ew control channel" 1
				"bsg ew defense channel" 1
				"bsg ew power channel" 1
				"bsg hangar service capacity" {hangar}
			crew 2
			fuel {fuel}
			shields 600
			hull {hull}
			system "OE Test System"
{vessel_port}{installed}		account
			credits 2000000
			score 400
		visited "OE Test System"
'''

LOAD = '''test "{name}"
	status active
	sequence
		inject "OE Pilot"
		input
			key l
		input
			key l
'''

PHOENIX = "BSG Colonial Arranque de contingencia Fenix"
ARGOS = "BSG Colonial Bancada de servicio de cubierta Argos"
ASCUA = "BSG Colonial Convertidor auxiliar Ascua"
LICENSE = "BSG Colonial Certificacion de escolta especial"
CASES = ("licencia-y-acumulacion", "sin-toma-de-hangar", "con-toma-de-hangar", "consumo-tylium", "recuperacion",
         "recuperacion-incapacitada")


def fixture(case):
    outfit = PHOENIX
    hangar, fuel, capacity, hull = 0, 300, 300, 1000
    recovery = case in {"recuperacion", "recuperacion-incapacitada"}
    installed = ""
    if case == "licencia-y-acumulacion":
        scenario = f'''		assert
			not "license: {LICENSE}"
		input
			key o
		input
			key Right
		input
			key b
		assert
			"outfit (flagship installed): {PHOENIX}" == 0
		input
			key Return
		apply
			set "license: {LICENSE}"
		input
			key b
		assert
			"outfit (flagship installed): {PHOENIX}" == 1
			"flagship attribute: delayed hull repair rate" == 560
			"flagship attribute: delayed hull fuel" == 160
			"flagship attribute: bsg ew defense channel" == 0
		input
			key b
		assert
			"outfit (flagship installed): {PHOENIX}" == 1
		input
			key Return
		input
			key s
		assert
			"outfit (flagship installed): {PHOENIX}" == 0
			"flagship attribute: bsg ew defense channel" == 1000
'''
    elif case in {"sin-toma-de-hangar", "con-toma-de-hangar"}:
        outfit = ARGOS
        hangar = int(case == "con-toma-de-hangar")
        dismissal = "" if hangar else "\t\tinput\n\t\t\tkey Return\n"
        scenario = f'''		apply
			set "license: {LICENSE}"
		assert
			"flagship attribute: bsg hangar service capacity" == {1000 * hangar}
		input
			key o
		input
			key Right
		input
			key b
		assert
			"outfit (flagship installed): {ARGOS}" == {hangar}
			"flagship attribute: bsg hangar service capacity" == 0
{dismissal}'''
    elif case == "consumo-tylium":
        outfit = ASCUA
        capacity = fuel = 12
        installed = f'\t\t\toutfits\n\t\t\t\t"{ASCUA}"\n'
        scenario = '''		assert
			"flagship fuel" == 12
			"flagship attribute: fuel energy" == 3000
		input
			key d
		input
			key Return
		label "espera"
		apply
			"oe pasos" += 1
		branch "fin"
			"flagship fuel" == 0
		branch "espera"
			"oe pasos" < 500
		label "fin"
		assert
			"flagship fuel" == 0
			not "flagship disabled"
'''
    else:
        installed = f'\t\t\toutfits\n\t\t\t\t"{PHOENIX}"\n\t\t\t\tHyperdrive\n'
        scenario = '''		apply
			set "oe daño"
		input
			key d
		input
			key Return
		label "impacto"
		apply
			"oe maniobras" += 1
'''
        if case == "recuperacion":
            scenario += '''		branch "herido"
			"flagship hull" < 910
		branch "impacto"
			"oe maniobras" < 800
		label "herido"
		assert
			"flagship hull" < 910
			"flagship hull" > 600
			not "flagship disabled"
		apply
			clear "oe daño"
		label "espera"
		apply
			"oe espera" += 1
		branch "fin"
			"flagship hull" >= 995
		branch "espera"
			"oe espera" < 650
		label "fin"
		assert
			"flagship hull" >= 995
			"flagship fuel" < 300
			not "flagship disabled"
'''
        else:
            scenario += '''		branch "incapacitado"
			has "flagship disabled"
		branch "impacto"
			"oe maniobras" < 800
		label "incapacitado"
		assert
			has "flagship disabled"
			"flagship hull" > 800
		apply
			clear "oe daño"
		label "espera"
		apply
			"oe espera" += 1
		branch "espera"
			"oe espera" < 650
		assert
			has "flagship disabled"
			"flagship hull" > 800
			"flagship fuel" == 300
'''

    save = SAVE.format(
        port='\t\tplanet "OE Test Port"\n',
        vessel_port='\t\t\tplanet "OE Test Port"\n',
        capacity=capacity, fuel=fuel, hull=hull, hangar=hangar, installed=installed,
    )
    shop = SHOP.format(outfit=outfit)
    if case == "consumo-tylium":
        save = save.replace("\t\t\t\thull 1000", "\t\t\t\thull 1000\n\t\t\t\tthrust 4\n\t\t\t\tturn 4")
    if recovery:
        # Controlled nonlethal damage lets the stock recovery code run in flight.
        shop = RECOVERY_HAZARD + shop.replace(
            "\tgovernment Republic", '\tgovernment Republic\n\thazard "OE Controlled Hull Damage" 1'
            '\n\t\tto spawn\n\t\t\thas "oe daño"'
        )
        save = save.replace(
            "\t\t\t\thull 1000",
            '\t\t\t\thull 1000\n\t\t\t\t"absolute threshold" '
            + ("600" if case == "recuperacion" else "980")
            + '\n\t\t\t\t"energy generation" 4\n\t\t\t\tthrust 4\n\t\t\t\tturn 4',
        )
    return shop + save + LOAD.format(name=f"OE {case}") + scenario + f'\t\tdebug "OE_PASS_{case}"\n'



def run(case, args):
    logfile = args.out / f"{case}.log"
    with TemporaryDirectory(prefix="cyrannus-outfits-test-") as directory:
        config = Path(directory)
        plugin = config / "plugins" / "zz-OutfitsFixture" / "data"
        plugin.mkdir(parents=True)
        (config / "plugins" / "Battlestar-Cyrannus").symlink_to(args.repo, target_is_directory=True)
        (plugin / "test.txt").write_text(fixture(case), encoding="utf-8")
        shutil.copyfile(args.source / "tests/integration/config/preferences.txt", config / "preferences.txt")
        env = {**os.environ, "SDL_VIDEODRIVER": "offscreen", "LIBGL_ALWAYS_SOFTWARE": "1",
               "ALSOFT_DRIVERS": "null", "XDG_CACHE_HOME": str(config / "cache")}
        invocation = [str(args.engine), "-r", str(args.resources), "-c", str(config),
                      "--tq-threads", "2", "--rng-seed", "42", "--test", f"OE {case}"]
        if case not in {"recuperacion", "recuperacion-incapacitada", "consumo-tylium"}:
            invocation.append("-d")
        try:
            with logfile.open("w", encoding="utf-8") as log:
                result = subprocess.run(invocation, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=90)
        except subprocess.TimeoutExpired:
            print(f"BLOCKED {case}: tiempo límite. {logfile}", flush=True)
            return False
        output = logfile.read_text(encoding="utf-8", errors="replace")
        if result.returncode or f'OE_PASS_{case}' not in output.splitlines():
            print(f"FAIL {case}: el motor no confirmó la prueba. {logfile}", flush=True)
            return False
        print(f"PASS {case}", flush=True)
        return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for path in ("repo", "engine", "resources", "source", "out"):
        parser.add_argument("--" + path, type=lambda value: Path(value).resolve(), required=True)
    parser.add_argument("cases", nargs="*", metavar="CASO")
    args = parser.parse_args()
    if any(case not in CASES for case in args.cases):
        parser.error("Casos válidos: " + ", ".join(CASES))
    args.out.mkdir(parents=True, exist_ok=True)
    results = [run(case, args) for case in (args.cases or CASES)]
    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
