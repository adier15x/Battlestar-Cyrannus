#!/usr/bin/env python3
"""Compara las variantes de recuperación con el motor oficial de Endless Sky."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import os
from pathlib import Path
import runpy
import shlex
import shutil
import subprocess
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[3]
LIBRARY = ROOT / "docs/combat_evolution/comprobar_motor.py"
CASES = (
    ("colonial", "Colonial Raptor", "BSG Colonial Arranque de contingencia Fenix",
     "Cylon Heavy Raider (Puesto de inspeccion)"),
    ("cylon", "Cylon Heavy Raider", "BSG Cylon Mantenimiento Grav",
     "Colonial Raptor (Puesto de inspeccion)"),
)


def control(model, repair):
    """Copia el montaje de producción, retirando su módulo de reparación."""
    path = ROOT / "data/patrullas_orbitales.txt"
    variant = f"{model} (Recuperacion veterana)"
    lines = path.read_text(encoding="utf-8").splitlines()
    start = lines.index(f'ship "{model}" "{variant}"') + 1
    end = lines.index("", start)
    contents = [line for line in lines[start:end] if shlex.split(line)[0] != repair]
    if len(contents) != end - start - 1:
        raise ValueError(f"El control debe retirar un único módulo de {variant}")
    name = f"{model} (Control de recuperacion)"
    return name, f'ship "{model}" "{name}"\n' + "\n".join(contents) + "\n"


def run(args, duel, case, seed, refit):
    faction, model, repair, opponent = case
    original, data = control(model, repair)
    active = f"{model} (Recuperacion veterana)" if refit else original
    name = "recuperacion"
    fixture = data + "\n" + duel(active, opponent, name)
    mode = "veterano" if refit else "control"
    output = args.out / f"duelo-{faction}-{seed}-{mode}.log"
    with TemporaryDirectory(prefix="cyrannus-duelo-") as temporary:
        config = Path(temporary)
        local = config / "plugins/zz_DueloPatrulla/data"
        local.mkdir(parents=True)
        (config / "plugins/Battlestar-Cyrannus").symlink_to(ROOT, target_is_directory=True)
        (local / "duelo.txt").write_text(fixture, encoding="utf-8")
        shutil.copyfile(args.source / "tests/integration/config/preferences.txt", config / "preferences.txt")
        env = {**os.environ, "SDL_VIDEODRIVER": "offscreen", "ALSOFT_DRIVERS": "null",
               "LIBGL_ALWAYS_SOFTWARE": "1", "XDG_CACHE_HOME": str(config / "cache")}
        command = [str(args.engine), "-r", str(args.resources), "-c", str(config),
                   "--tq-threads", "2", "--rng-seed", str(seed), "--test", f"CE {name}"]
        with output.open("w", encoding="utf-8") as log:
            subprocess.run(command, env=env, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=180)
    markers = [line for line in output.read_text(encoding="utf-8").splitlines() if line.startswith("CE_COMBAT_")]
    if len(markers) != 1:
        raise RuntimeError(f"Se esperaba una incapacitación en {output}")
    winner = faction if markers[0].endswith("_BLUE") else "oponente"
    print(f"{faction} / {seed} / {mode} / {winner}", flush=True)
    return faction, seed, mode, winner


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("engine", "resources", "source", "out"):
        parser.add_argument("--" + key, required=True, type=lambda value: Path(value).resolve())
    parser.add_argument("--jobs", type=int, default=2)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    duel = runpy.run_path(str(LIBRARY))["duel"]
    with ThreadPoolExecutor(args.jobs) as pool:
        futures = [pool.submit(run, args, duel, case, seed, refit)
                   for case in CASES for seed in (42, 73) for refit in (False, True)]
        rows = [future.result() for future in futures]
    with (args.out / "duelos.csv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(("faccion", "semilla", "montaje", "ganador"))
        writer.writerows(rows)


if __name__ == "__main__":
    main()
