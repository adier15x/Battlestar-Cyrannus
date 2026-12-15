#!/usr/bin/env python3
"""Compara dos inicios de campaña y dos entregas de suministro en el motor."""
import argparse
import csv
import os
from pathlib import Path
import runpy
import subprocess


ROOT = Path(__file__).resolve().parents[3]
SHIP_DATA = ROOT / "docs/electronic_warfare/02_implementacion/pruebas/regresion"
SUPPLY = {"colonial": "Colonial", "cylon": "Cylon"}
ITINERARIES = {
    "colonial": (("Alecto Fields", "Tylium Steps"), "Tylium Steps Anchorage"),
    "cylon": (("Ash Refinery",), "Ash Refinery Anchorage"),
}
TANK = "BSG Industrial Deposito intermodal de tylium"


def one(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"No se encontró el punto de inserción único {old!r}")
    return text.replace(old, new, 1)


def supply(faction, fitted, deliver):
    content = (SHIP_DATA / f"supply-{faction}.txt").read_text(encoding="utf-8")
    mission = f"LV {SUPPLY[faction]} Supply Arc 1"
    if fitted:
        content = one(content, '\t\t\t\tHyperdrive\n', f'\t\t\t\tHyperdrive\n\t\t\t\t"{TANK}"\n')
        content = one(content, "\t\t\tcredits 100000\n", "\t\t\tcredits 63000\n")
        content = one(content, "\t\t\tfuel 300\n", "\t\t\tfuel 455\n")
    fuel, cargo, balance = (455, 43, 63000) if fitted else (300, 50, 100000)
    assertions = (
        f'\t\t\t"flagship attribute: fuel capacity" == {fuel * 1000}\n'
        f'\t\t\t"flagship attribute: cargo space" == {cargo * 1000}\n'
        f'\t\t\tcredits == {balance}\n'
    )
    content = one(content, '\t\t\thas "flagship landed"\n',
                  '\t\t\thas "flagship landed"\n' + assertions)
    if deliver:
        stops, destination = ITINERARIES[faction]
        # The test checks the expected reserve after following the actual jump route.
        content += '\t\tcall "Depart"\n'
        for stop in stops:
            content += (f'\t\tnavigate\n\t\t\ttravel "{stop}"\n'
                        '\t\tinput\n\t\t\tcommand jump\n'
                        f'\t\tlabel "{stop}"\n\t\tbranch "{stop}"\n'
                        f'\t\t\tnot "flagship system: {stop}"\n')
        remaining = fuel - 100 * len(stops)
        content += (f'\t\tassert\n\t\t\t"flagship fuel" == {remaining}\n'
                    f'\t\tnavigate\n\t\t\t"travel destination" "{destination}"\n'
                    '\t\tcall "Land"\n\t\tcall "Skip Mission"\n'
                    f'\t\tassert\n\t\t\t"{mission}: done" >= 1\n'
                    f'\t\t\tcredits >= {balance + 34000}\n\t\t\tcredits <= {balance + 35000}\n')
    else:
        remaining = ""
    content += f'\t\tdebug "OE_TRAMO_{faction}_OK"\n'
    return content, (fuel, cargo, balance, mission, remaining)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for key in ("base", "engine", "resources", "source", "out"):
        ap.add_argument("--" + key, required=True, type=lambda value: Path(value).resolve())
    ap.add_argument("--entregas", action="store_true", help="comprueba el trayecto y la entrega")
    ap.add_argument("--sin-inicios", action="store_true", help="ejecuta solo los perfiles de suministro")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    starts = () if args.sin_inicios else (("base", args.base), ("expansion", ROOT))
    for label, checkout in starts:
        logfile = args.out / f"inicios-{label}.log"
        with logfile.open("w", encoding="utf-8") as output:
            subprocess.run(["bash", str(checkout / "docs/campaign_evolution/probar_motor.sh"),
                            str(args.engine), str(args.resources)], stdout=output,
                           stderr=subprocess.STDOUT, check=True, timeout=300,
                           env={**os.environ, "SDL_VIDEODRIVER": "offscreen"})
        proof = logfile.read_text(encoding="utf-8").splitlines()
        for faction in SUPPLY:
            if f"CYRANNUS_START_OK_{faction}" not in proof:
                raise RuntimeError(f"El motor no confirmó el inicio {faction} en {label}")
    script = ROOT / "docs/combat_evolution/comprobar_motor.py"
    engine_runner = runpy.run_path(str(script))["run"]
    common = args.source / "tests/integration/config/plugins/integration-tests/data/tests/tests_common.txt"
    common_data = common.read_text(encoding="utf-8")
    rows = []
    for faction, display in SUPPLY.items():
        for fitted, checkout in ((False, args.base), (True, ROOT)):
            name = f"Audit Supply {display} Retry"
            fragment, data = supply(faction, fitted, args.entregas)
            label = "deposito" if fitted else "base"
            log = args.out / f"suministro-{faction}-{label}.log"
            engine_runner(name, fragment + "\n" + common_data, checkout, args.engine,
                          args.resources, args.source, log)
            if f"OE_TRAMO_{faction}_OK" not in log.read_text(encoding="utf-8").splitlines():
                raise RuntimeError(f"No se completó el escenario {faction}/{label}")
            fuel, cargo, balance, mission, remaining = data
            rows.append((faction, label, fuel, cargo, balance, mission, 2, int(not args.entregas),
                         int(args.entregas), remaining))
            print(f"PASS {faction}/{label}", flush=True)
    with (args.out / "campana.csv").open("w", newline="", encoding="utf-8") as handle:
        table = csv.writer(handle, lineterminator="\n")
        table.writerow(("faccion", "configuracion", "capacidad_combustible", "bodega_t", "creditos_perfil",
                        "mision", "ofertas", "activa", "completada", "combustible_antes_de_aterrizar"))
        table.writerows(rows)


if __name__ == "__main__":
    main()
