#!/usr/bin/env python3
"""Reabre préstamos reales de perfiles aislados, con estados de estacionamiento controlados."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import shutil
import subprocess
import uuid

from probar_motor import HQS, check, depart, key, queue_offer, run_engine, step


def variant(text, model, low, kind):
    pattern = re.compile(r'^ship ' + re.escape(f'"{model}"') + r'[^\n]*(?:\n\t[^\n]*)*', re.M)
    loan = pattern.search(text)
    assert loan, model
    flags = (f'conditions\n\t"bsg32 loan pending {low} 1"\n'
             f'\t"bsg32 trial issued {low} 1"\n\t"bsg32 trial active"\n')
    assert text.count("\nconditions\n") == 1
    text = text.replace("\nconditions\n", "\n" + flags)
    loan = pattern.search(text)
    if kind == "lost":
        text = text[:loan.start()] + text[loan.end():]
        return re.sub(r'^"gifted ships"\n\t"bsg32 loan [^"\n]+" [^\n]+\n', "", text, flags=re.M)
    if kind == "last":
        return re.sub(r'^(ship Bounder(?:\n\t[^\n]*)*)', r'\1\n\tparked', text, count=1, flags=re.M)
    original = loan.group()
    renamed = re.sub(r'^\tname .*$', '\tname "Mi unidad de ensayo"', original, count=1, flags=re.M)
    parked = (renamed if kind == "same_model" else original) + "\n\tparked"
    if kind == "same_model":
        alternate = re.sub(r'^\tuuid .*$', f'\tuuid {uuid.uuid4()}', parked, count=1, flags=re.M)
        alternate = alternate.replace("Mi unidad de ensayo", "Casco legitimo")
        parked += "\n" + alternate
    return text[:loan.start()] + parked + text[loan.end():]


def verify_snapshot(config, model, remaining, case):
    text = (config / "saves/a b.txt").read_text(encoding="utf-8")
    ships = re.findall(r'^ship [^\n]+(?:\n\t[^\n]*)*', text, re.M)
    loans = [ship for ship in ships if ship.startswith(f'ship "{model}"')]
    assert len(loans) == remaining, (case, len(loans), remaining)
    if case.endswith("same_model"):
        assert any('\tname "Casco legitimo"' in ship for ship in loans)
    assert any(ship.startswith("ship Bounder") for ship in ships)


def one(case, side, kind, args):
    low = side.lower()
    _, port = HQS[side]
    model = f"BSG32 Trial {side} 1"
    config = args.out / case
    shutil.copytree(args.seeds / f"{low}_seed", config, symlinks=True)
    plugin = config / "plugins/Battlestar-Cyrannus"
    plugin.unlink()
    plugin.symlink_to(args.repo)
    for save in (config / "saves").glob("*~~*.txt"):
        save.unlink()
    pilot = config / "saves/a b.txt"
    (config / "recent.txt").write_text(str(pilot), encoding="utf-8")
    snapshot = variant(pilot.read_text(encoding="utf-8"), model, low, kind)
    mission_id = f"BSG32 {side} Trial 1 {'Lost' if kind == 'lost' else 'Return'}"
    pilot.write_text(queue_offer(snapshot, args.repo, "flight_progression32.txt", mission_id, port),
                     encoding="utf-8")

    sequence = key("l") + key("l")
    pending = (args.original and kind != "lost") or kind == "last"
    remaining = (2 if kind == "same_model" else 1) if pending else (1 if kind == "same_model" else 0)
    if not pending:
        flag = f"bsg32 loan pending {low} 1"
        sequence += key("Return") + step("label settled") + step("apply", '"rewards wait" += 1')
        sequence += step("branch settled", '"rewards wait" < 180', f'has "{flag}"') + key("Return")
    sequence += check(f'{"has" if pending else "not"} "bsg32 loan pending {low} 1"',
                      f'"ship model (all): {model}" == {remaining}')
    sequence += depart() + step(f'debug "FRONTIER_OK_{case}"')
    fixture = config / "plugins/z_ShipRewardsFixture/data/return.txt"
    fixture.write_text(f'test "Frontier {case}"\n\tstatus active\n\tsequence\n{sequence}')
    try:
        code = run_engine(args, config, case)
        if code or f"FRONTIER_OK_{case}" not in (config / "test.log").read_text():
            return f"FALLO motor, salida {code}"
        verify_snapshot(config, model, remaining, case)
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
    cli.add_argument("--case", action="append")
    cli.add_argument("--original", action="store_true")
    cli.add_argument("--timeout", type=int, default=65)
    args = cli.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    kinds = ("parked", "same_model", "last", "lost")
    cases = {f"{side.lower()}_{kind}": (side, kind) for side in HQS for kind in kinds}
    chosen = args.case or list(cases)
    ok = True
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = {case: pool.submit(one, case, *cases[case], args) for case in chosen}
        for case, job in jobs.items():
            result = job.result()
            print(f"{case}: {result}", flush=True)
            ok &= result == "OK"
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
