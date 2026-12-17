#!/usr/bin/env python3
"""Duelo nativo emparejado entre Glaive y Spectre, con y sin Cerbero."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import importlib.util
from pathlib import Path
from types import SimpleNamespace

from ejecutar import HERE, MOTOR_SHA, native, refit_outfits

SEEDS = (42, 61, 83, 109, 127, 149, 173, 197, 223, 251)
CERBERO = "BSG Colonial Blindaje compuesto Cerbero"


def make_fixture(repo, case, fitted):
    source = HERE.parent.parent / "combat_evolution/comprobar_motor.py"
    spec = importlib.util.spec_from_file_location("combat_evolution", source)
    ce = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ce)
    hull = "Colonial Glaive"
    if fitted:
        loadout = refit_outfits(repo, hull, "")
        hull = "Audit Cerbero Glaive"
        variant = f'ship "Colonial Glaive" "{hull}"\n{loadout}\t\t"{CERBERO}"\n'
    else:
        variant = ""
    data = ce.duel(hull, "Cylon Spectre", case)
    data = data.replace(f'test "CE {case}"', f'test "Audit {case}"')
    data = data.replace('\t\tlabel "watch"\n', '\t\tlabel "watch"\n\t\tapply\n\t\t\t"audit duelo pasos" += 1\n')
    data = data.replace('\t\t\t"CE Trial: active" == 1\n\t\tlabel "blue"',
                        '\t\t\t"audit duelo pasos" < 6000\n'
                        '\t\tbranch "done"\n\t\t\talways\n\t\tlabel "blue"')
    return variant + data + f'\t\tdebug "AUDIT_OK_{case}"\n'


def run_one(args, seed, fitted):
    config = "cerbero" if fitted else "fabrica"
    case = f"duelo-{seed}-{config}"
    setup = SimpleNamespace(**{**vars(args), "seed": seed})
    status, log = native(setup, case, make_fixture(args.repo, case, fitted))
    output = log.read_text(encoding="utf-8", errors="replace")
    if f"CE_COMBAT_{case}_RED" in output:
        result = "Glaive incapacitada"
    elif f"CE_COMBAT_{case}_BLUE" in output:
        result = "Spectre incapacitada"
    else:
        result = "Sin incapacitación en la ventana" if status == "PASS" else ""
    print(seed, config, status, result, flush=True)
    return seed, config, status, result, log.relative_to(args.out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for path in ("repo", "engine", "resources", "source", "out"):
        parser.add_argument(f"--{path}", type=Path, required=True)
    parser.add_argument("--seed", type=int, action="append")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--timeout", type=int, default=125)
    args = parser.parse_args()
    from subprocess import check_output
    if check_output(["git", "-C", args.source, "rev-parse", "HEAD"], text=True).strip() != MOTOR_SHA:
        parser.error("Se requieren las fuentes del tag 0.11.4")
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
