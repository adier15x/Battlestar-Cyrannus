#!/usr/bin/env python3
"""Ejecuta escenarios de entregas con pilotos aislados y conserva sus guardados."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import importlib.util
import os
from pathlib import Path
import re
import shlex
import subprocess
import uuid

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("frontier", HERE.parent / "beyond_the_frontier/probar_motor.py")
frontier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(frontier)
step, key, check = frontier.step, frontier.key, frontier.test
HQS = {"Colonial": ("Caprica (BSG)", "Caprica (BSG)"), "Cylon": ("Sector Cylon", "Cylon Bastion")}


@dataclass(frozen=True)
class Scenario:
    data: str
    model: str
    gift_id: str
    names: tuple = ()
    deck: tuple = ()


def depart(label="departure"):
    return key("d") + step(f"label {label}") + step(f"branch {label}", 'has "flagship landed"')


def scenario(case, side, prerequisites, exercise, model, gift_id, names=(), *, source=None, ship="Bounder", deck=()):
    system, planet = source or HQS[side]
    data = frontier.pilot(case, system, planet, prerequisites, exercise, ship=ship)
    return Scenario(data, model, gift_id, names, deck)


def choice_at(position):
    return key("Down") * position + key("Return") + key("Return")


def assert_owned(model, quantity=1):
    return check(f'"ship model (all): {model}" == {quantity}')


def cases():
    entries = {}
    for side in HQS:
        low = side.lower()
        marks = f'bsg {low} military marks'
        standing = f'"reputation: BSG {side}" = 40'
        capital = "Colonial Battlestar" if side == "Colonial" else "Cylon Basestar"
        title = "Resolute" if side == "Colonial" else "Continuum"
        fighter = "Viper Mk II" if side == "Colonial" else "Cylon Raider (Hangar)"
        capital_setup = [standing, f'"{marks}" = 127', f'set "BSG {side} Front 3: done"',
                         f'set "bsg {low} military promotion 4"']
        entries[f"{low}_promotion"] = scenario(
            f"{low}_promotion", side, capital_setup,
            choice_at(0) + check(f'has "bsg {low} military promotion 5"', f'has "license: BSG {side} Capital Command"')
            + assert_owned(capital) + assert_owned(fighter, 2) + depart()
            + assert_owned(capital) + assert_owned(fighter, 2),
            capital, f"bsg13 {low} capital hull", (title,),
            deck=tuple((fighter, f"{title} Cubierta {i}") for i in (1, 2)),
        )
        entries[f"{low}_capital_defer"] = scenario(
            f"{low}_capital_defer", side, capital_setup,
            step("apply", '"commission balance" = credits') + key("Down") + key("Return")
            + check(f'not "bsg {low} military promotion 5"', f'not "license: BSG {side} Capital Command"')
            + check('credits == "commission balance"')
            + assert_owned(capital, 0) + assert_owned(fighter, 0),
            capital, "",
        )
        veteran = "Colonial Viper Mk VII" if side == "Colonial" else "Cylon War Raider"
        escort, escort_name, line, line_name = (("Colonial Scythe", "Guardia de Picon", "Colonial Aesir", "Meridiano de Acero")
                                                 if side == "Colonial" else
                                                 ("Cylon Banshee", "Nodo Silente", "Cylon Fenrir", "Aqueronte"))
        for tier, model, name, previous, flags, certification, gift in (
            ("escort", escort, escort_name, veteran,
             [f'set "BSG33 {side} Veteran 8: done"', f'set "bsg {low} escort rescue credited"'],
             f"bsg32 {low} escort certified", f"bsg32 {low} permanent Escort"),
            ("line", line, line_name, escort, [f'set "BSG {side} Development 07: done"'],
             f"bsg14 {low} line assigned", f"bsg14 {low} line hull"),
        ):
            case = f"{low}_commission_{tier}"
            entries[case] = scenario(
                case, side, [standing, *flags],
                choice_at(0) + check(f'has "{certification}"') + assert_owned(model)
                + depart() + assert_owned(model),
                model, gift, (name,), ship=previous,
            )
        models = (("Colonial Viper (Advanced)", "Colonial Raptor (Advanced, Artillery)")
                  if side == "Colonial" else ("Cylon Raider (Advanced)", "Cylon Heavy Raider (Advanced, Artillery)"))
        given_names = ("Vigia-03", "Baluarte-04") if side == "Colonial" else ("Matriz-03", "Reticula-04")
        setup = [standing, f'set "BSG {side} Development 04: done"']
        for option, (model, given) in enumerate(zip(models, given_names)):
            case = f"{low}_light_{option + 1}"
            entries[case] = scenario(
                case, side, setup,
                choice_at(option) + check(f'has "bsg32 {low} advanced assigned"') + assert_owned(model)
                + depart() + assert_owned(model),
                model, f"bsg32 {low} permanent Light", (given,),
            )
        case = f"{low}_defer"
        entries[case] = scenario(
            case, side, setup,
            key("Down") * 2 + key("Return") + check(f'not "bsg32 {low} advanced assigned"')
            + assert_owned(models[0], 0) + assert_owned(models[1], 0),
            models[0], "", (),
        )
    return entries


def return_seed(case, side, repo):
    low = side.lower()
    model = f"BSG32 Trial {side} 1"
    gift = re.search(
        rf'^(\t\t"give" "ship" "{model}" "[^"\n]+")\n(\t\t\t"id" "[^"\n]+")',
        (repo / "data/flight_progression32.txt").read_text(encoding="utf-8"), re.M,
    )
    assert gift is not None, model
    give, identity = gift.groups()
    name = shlex.split(give.strip())[-1]
    gift_id = shlex.split(identity.strip())[-1]
    _, planet = HQS[side]
    info = scenario(case, side, ['set "rewards seed ready"'], assert_owned(model) + depart(),
                    model, gift_id, (name,))
    fixture = (
        f'\nmission "A Rewards seed {side}"\n'
        f'\tlanding\n\tinvisible\n\tnon-blocking\n\tsource "{planet}"\n'
        f'\tto offer\n\t\thas "rewards seed ready"\n'
        f'\ton offer\n{give}\n{identity}\n\t\tclear "rewards seed ready"\n'
    )
    return Scenario(info.data + fixture, model, gift_id, (name,))


def verify_save(config, case, info, original):
    saves = list((config / "saves").glob("*.txt"))
    saves = [save for save in saves if "~" not in save.stem]
    if len(saves) != 1:
        raise ValueError(f"se esperaba un piloto guardado, se encontraron {saves}")
    text = saves[0].read_text(encoding="utf-8")
    player_ships = re.findall(r"^ship [^\n]+(?:\n\t[^\n]*)*", text, re.M)
    if len(player_ships) != (2 if info.gift_id else 1) + len(info.deck):
        raise ValueError(f"{case}: flota inesperada: {player_ships}")
    if not info.gift_id:
        return
    gift_ids = re.search(r'^"gifted ships"(?:\n\t[^\n]+)+', text, re.M)
    assert gift_ids, info.gift_id
    gifts = dict(shlex.split(line.strip()) for line in gift_ids.group().splitlines()[1:])
    assert info.gift_id in gifts, (info.gift_id, gifts)
    matching = [ship for ship in player_ships
                if shlex.split(ship.splitlines()[0])[1] == info.model]
    assert len(matching) == 1, case
    actual = matching[0]
    attrs = {shlex.split(line.strip())[0]: shlex.split(line.strip())[1:]
             for line in actual.splitlines()[1:] if line.startswith("\t") and not line.startswith("\t\t")}
    assert attrs["uuid"] == [gifts[info.gift_id]], (case, attrs["uuid"], gifts)
    actual_name, = attrs["name"]
    if not original or case.endswith("_promotion"):
        assert actual_name in info.names, (actual_name, info.names)
    for model, name in info.deck:
        assert any(shlex.split(ship.splitlines()[0])[1] == model and f'\n\tname "{name}"\n' in ship
                   for ship in player_ships), (case, model, name)
    print(f"{case}: {info.model}, {actual_name}, UUID registrado", flush=True)



def execute(case, info, args):
    config = args.out / case
    config.mkdir()
    fixture_dir = config / "plugins/z_ShipRewardsFixture/data"
    fixture_dir.mkdir(parents=True)
    (config / "plugins/Battlestar-Cyrannus").symlink_to(args.repo)
    (fixture_dir / "scenario.txt").write_text(info.data, encoding="utf-8")
    help_lines = (args.resources / "data/_ui/help.txt").read_text().splitlines()
    prefs = [f'"help: {line.split(chr(34))[1]}" 1' for line in help_lines if line.startswith('help "')]
    (config / "preferences.txt").write_text("\n".join(prefs) + "\n")
    try:
        code = run_engine(args, config, case)
        if code or f"FRONTIER_OK_{case}" not in (config / "test.log").read_text():
            return f"FALLO motor, salida {code}"
        if not case.endswith("_defer"):
            verify_save(config, case, info, args.original)
    except (AssertionError, ValueError, subprocess.TimeoutExpired) as exc:
        return f"FALLO {exc}"
    return "OK"


def run_engine(args, config, case):
    env = {**os.environ, "SDL_VIDEODRIVER": "offscreen",
           "ALSOFT_DRIVERS": "null", "LIBGL_ALWAYS_SOFTWARE": "1"}
    command = [args.engine, "-r", args.resources, "-c", config, "--test", f"Frontier {case}"]
    with (config / "test.log").open("w") as stream:
        return subprocess.run(command, env=env, stdout=stream, stderr=subprocess.STDOUT,
                              timeout=args.timeout, check=False).returncode


def queue_offer(snapshot, repo, filename, mission_id, port):
    # A save preserves its offer queue. Use the unmodified definition and give
    # the cached instance a UUID and the ordinary local destination if needed.
    text = (repo / "data" / filename).read_text(encoding="utf-8")
    template = re.search(r'^"mission" "' + re.escape(mission_id) +
                         r'"(\n\t[^\n]*)+', text, re.M)
    assert template, mission_id
    data = template.group().replace('"mission"', '"available mission"', 1)
    data += f'\n\tuuid {uuid.uuid4()}\n'
    if not re.search(r'^\t"?destination"? ', data, re.M):
        data += f'\tdestination "{port}"\n'
    return snapshot + "\n" + data


def main():
    scenarios = cases()
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("engine", type=lambda path: Path(path).absolute())
    cli.add_argument("resources", type=lambda path: Path(path).resolve())
    cli.add_argument("--repo", type=lambda path: Path(path).resolve(), default=HERE.parents[1])
    cli.add_argument("--out", type=lambda path: Path(path).resolve(), required=True)
    seed_cases = {f"{side.lower()}_seed": side for side in HQS}
    stock_seeds = {
        f"{side.lower()}_stock": scenario(f"{side.lower()}_stock", side, [], depart(), model, "", ship=model)
        for side, model in (("Colonial", "Colonial Scythe"), ("Cylon", "Cylon Wraith"))
    }
    scenarios.update(stock_seeds)
    cli.add_argument("--case", action="append", choices=[*scenarios, *seed_cases])
    cli.add_argument("--original", action="store_true", help="Admite el nombre generado por el motor en la línea base")
    cli.add_argument("--timeout", type=int, default=90)
    cli.add_argument("--workers", type=int, default=2)
    args = cli.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    selected = args.case or list(cases())
    for case in selected:
        if case in seed_cases:
            scenarios[case] = return_seed(case, seed_cases[case], args.repo)
    passed = True
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        jobs = {case: pool.submit(execute, case, scenarios[case], args) for case in selected}
        for case, job in jobs.items():
            result = job.result()
            print(f"{case}: {result}", flush=True)
            passed &= result == "OK"
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
