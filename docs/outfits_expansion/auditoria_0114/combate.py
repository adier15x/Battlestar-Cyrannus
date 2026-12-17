#!/usr/bin/env python3
"""Duelo nativo emparejado entre Glaive y Spectre, con y sin Cerbero."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import importlib.util
from pathlib import Path
from types import SimpleNamespace

from ejecutar import ARGOS, ASCUA, CONTROL, GRAV, HERE, native, refit_outfits, verify_motor

SEEDS = (42, 61, 83, 109, 127, 149, 173, 197, 223, 251)
CERBERO = "BSG Colonial Blindaje compuesto Cerbero"


def make_fixture(repo, case, fitted, encounter="duelo"):
    source = HERE.parent.parent / "combat_evolution/comprobar_motor.py"
    spec = importlib.util.spec_from_file_location("combat_evolution", source)
    ce = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ce)
    hull = "Colonial Glaive"
    if fitted and encounter == "duelo":
        loadout = refit_outfits(repo, hull, "")
        hull = "Audit Cerbero Glaive"
        variant = f'ship "Colonial Glaive" "{hull}"\n{loadout}\t\t"{CERBERO}"\n'
    else:
        variant = ""
    data = ce.duel(hull, "Cylon Spectre", case)
    if encounter != "duelo":
        layouts = {
            "colonial": (("Colonial Battlestar", CONTROL, ARGOS), ("Colonial Rhino", "", ASCUA)),
            "cylon": (("Cylon Basestar", GRAV, ARGOS), ("Cylon Spectre", "", "BSG Cylon Bus superconductor Nexo")),
        }
        formations = {
            "colonial": ("Colonial Glaive", "Colonial Battlestar", "Colonial Rhino", "Viper Mk II"),
            "cylon": ("Cylon Spectre", "Cylon Basestar", "Cylon Wraith", "Cylon Raider (Hangar)"),
        }
        replacements = {}
        for model, old, upgrade in layouts[encounter]:
            if fitted:
                name = f"zz Audit fleet {model}"
                variant += f'ship "{model}" "{name}"\n{refit_outfits(repo, model, old)}\t\t"{upgrade}"\n'
                replacements[model] = name
        for side, lineup in formations.items():
            leader, *members = lineup
            anchor = f'\t\tship "{leader}"\n\t\ton disable'
            formation = [replacements.get(ship, ship) if side == encounter else ship for ship in (leader, *members)]
            fleet = "".join(f'\t\tship "{ship}" "{side} {index}"\n'
                            for index, ship in enumerate(formation, 1))
            data = data.replace(anchor, fleet + "\t\ton disable", 1)
    data = data.replace(f'test "CE {case}"', f'test "Audit {case}"')
    data = data.replace('\t\tlabel "watch"\n', '\t\tlabel "watch"\n\t\tapply\n\t\t\t"audit duelo pasos" += 1\n')
    data = data.replace('\t\t\t"CE Trial: active" == 1\n\t\tlabel "blue"',
                        '\t\t\t"audit duelo pasos" < 6000\n'
                        '\t\tbranch "done"\n\t\t\thas "CE range pilot"\n\t\tlabel "blue"')
    return variant + data + f'\t\tdebug "AUDIT_OK_{case}"\n'


def run_one(args, seed, fitted):
    config = ("cerbero" if args.encounter == "duelo" else "equipada") if fitted else "fabrica"
    case = f"{args.encounter}-{seed}-{config}"
    setup = SimpleNamespace(**{**vars(args), "seed": seed})
    status, log = native(setup, case, make_fixture(args.repo, case, fitted, args.encounter))
    output = log.read_text(encoding="utf-8", errors="replace")
    if f"CE_COMBAT_{case}_RED" in output:
        result = "Glaive incapacitada" if args.encounter == "duelo" else "Primera baja operativa colonial"
    elif f"CE_COMBAT_{case}_BLUE" in output:
        result = "Spectre incapacitada" if args.encounter == "duelo" else "Primera baja operativa cylon"
    else:
        result = "Sin incapacitación en la ventana" if status == "PASS" else ""
    print(seed, config, status, result, flush=True)
    return seed, config, status, result, log.relative_to(args.out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for path in ("repo", "engine", "resources", "source", "out"):
        parser.add_argument(f"--{path}", type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--seed", type=int, action="append")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--timeout", type=int, default=125)
    parser.add_argument("--encounter", choices=("duelo", "colonial", "cylon"), default="duelo",
                        help="Cambia el lado equipado de la formación; conserva la composición de ambos bandos")
    args = parser.parse_args()
    verify_motor(args, parser)
    args.out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        pending = [pool.submit(run_one, args, seed, fitted)
                   for seed in args.seed or SEEDS for fitted in (False, True)]
        rows = [job.result() for job in pending]
    with (args.out / "duelos.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("semilla", "ajuste", "estado", "resultado", "log"))
        writer.writerows(rows)
    return 0 if all(row[2] == "PASS" for row in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
