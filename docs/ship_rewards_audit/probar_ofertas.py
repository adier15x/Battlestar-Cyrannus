#!/usr/bin/env python3
"""Acepta préstamos y modernizaciones reales desde ofertas guardadas."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import shutil
import subprocess

from probar_motor import HQS, Scenario, assert_owned, choice_at, check, depart, key, queue_offer, run_engine, step, verify_save


def run(side, kind, args):
    low = side.lower()
    case = f"{low}_cached_{kind}"
    _, port = HQS[side]
    previous = "Colonial Scythe" if side == "Colonial" else "Cylon Wraith"
    position = 1 if side == "Colonial" else 2
    if kind == "loan":
        model = f"BSG32 Trial {side} 1"
        mission = f"BSG32 {side} Trial 1"
        filename = "flight_progression32.txt"
        prereqs = f'\t"BSG32 {side} Flight 2: done"\n'
        after = (f'has "{mission}: active"', f'has "bsg32 loan pending {low} 1"')
        expected = "Peregrine E-01" if side == "Colonial" else "Mnemosyne E-01"
        gift_id = f"bsg32 loan {low} 1"
        open_offer = key("p")
    else:
        model = previous + " (Advanced)"
        mission = f"BSG14 {side} Escort Upgrade {position}"
        filename = "zz_cyrannus_commissions14.txt"
        prereqs = (f'\t"bsg32 {low} escort certified"\n'
                   f'\t"BSG32 {side} Escort 2: done"\n\t"bsg32 {low} Escort choice" {position}\n')
        after = (f'has "bsg14 {low} escort advanced"',)
        expected = "Juramento de Picon" if side == "Colonial" else "Erebo"
        gift_id = f"bsg14 {low} escort advanced hull"
        open_offer = ""
    config = args.out / case
    shutil.copytree(args.seeds / f"{low}_stock", config, symlinks=True)
    plugin = config / "plugins/Battlestar-Cyrannus"
    plugin.unlink()
    plugin.symlink_to(args.repo)
    for path in (config / "saves").glob("*~~*.txt"):
        path.unlink()
    pilot = config / "saves/a b.txt"
    (config / "recent.txt").write_text(str(pilot), encoding="utf-8")
    text = pilot.read_text(encoding="utf-8")
    # Represent a pilot in good standing, required by the current loan offer.
    text, standing = re.subn(r'^\t"BSG ' + side + r'" -?\d+\s*$', f'\t"BSG {side}" 40',
                             text, count=1, flags=re.M)
    assert standing == 1, side
    conditions = "conditions\n" + prereqs
    assert len(re.findall(r"^conditions$", text, re.M)) == 1
    text = text.replace("\nconditions\n", "\n" + conditions)
    pilot.write_text(queue_offer(text, args.repo, filename, mission, port),
                     encoding="utf-8")
    sequence = key("l") + key("l") + open_offer + choice_at(0)
    sequence += check(*after) + assert_owned(model) + assert_owned(previous)
    sequence += depart() + step(f'debug "FRONTIER_OK_{case}"')
    (config / "plugins/z_ShipRewardsFixture/data/offer.txt").write_text(
        f'test "Frontier {case}"\n\tstatus active\n\tsequence\n{sequence}', encoding="utf-8")
    try:
        code = run_engine(args, config, case)
        if code or f"FRONTIER_OK_{case}" not in (config / "test.log").read_text():
            return f"FALLO motor, salida {code}"
        verify_save(config, case, Scenario("", model, gift_id, (expected,)),
                    args.original)
    except (AssertionError, ValueError, subprocess.TimeoutExpired) as exc:
        return f"FALLO {exc}"
    return "OK"


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("engine", type=lambda path: Path(path).absolute())
    cli.add_argument("resources", type=lambda path: Path(path).resolve())
    cli.add_argument("--repo", type=lambda path: Path(path).resolve(), default=Path(__file__).resolve().parents[2])
    cli.add_argument("--seeds", type=Path, required=True)
    cli.add_argument("--out", type=lambda path: Path(path).resolve(), required=True)
    cli.add_argument("--original", action="store_true")
    cli.add_argument("--timeout", type=int, default=60)
    cli.add_argument("--kind", choices=("loan", "upgrade"), action="append")
    args = cli.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = {(side, kind): pool.submit(run, side, kind, args)
                for kind in args.kind or ("loan", "upgrade") for side in HQS}
        results = {case: job.result() for case, job in jobs.items()}
    for (side, kind), result in results.items():
        print(f"{side} {kind}: {result}")
    return 0 if all(result == "OK" for result in results.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
