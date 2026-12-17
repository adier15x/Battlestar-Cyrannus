#!/usr/bin/env python3
"""Pruebas de auditoría en el ejecutable oficial de Endless Sky 0.11.4."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from decimal import Decimal
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SEED = 42
PORT = "Balance Test Port"
SYSTEM = "Balance Test System"
ARGOS = "BSG Colonial Bancada de servicio de cubierta Argos"
ASCUA = "BSG Colonial Convertidor auxiliar Ascua"
CONTROL = "BSG Colonial Control de Cubierta"
GRAV = "BSG Cylon Mantenimiento Grav"
APP_VERSION = "0.11.4"
MOTOR_SHA = "406661ebc4920816d02ac66e7e89e18554cfe0c8"

# Excepciones a la primera clave numérica del catálogo. Remos comprueba
# una montura consumida. El panel aplica estas claves al casco tras comprar.
METRICS = {"Remos": ("turret mounts", -1000)}
SHOP_SEARCHES = {"Colonial": "infanter", "Centurion": "centuri", "tylium": "intermodal",
                 "Fria": "buses", "Module": "auxiliary power"}
MARKETS = {
    "Picon Orbital Yards": "Picon (BSG)",
    "Bastion Service Array": "Sector Cylon",
    "Cylon Bastion": "Sector Cylon",
    "Forgewater Anchorage": "Forgewater",
    "Ash Refinery Anchorage": "Ash Refinery",
}
HARNESS = """outfitter "Balance Test Stock"
	"{outfit}"

planet "Balance Test Port"
	landscape "land/desert0"
	description "Taller de pruebas con un solo producto."
	port
		services all
		recharges all
	outfitter "Balance Test Stock"

system "Balance Test System"
	pos 53000 53700
	habitable 1000
	government Republic
	object "Balance Test Port"
		sprite "planet/earth"
		distance 800
		period 500
"""


def step(action, *lines):
    return f"\t\t{action}\n" + "".join(f"\t\t\t{line}\n" for line in lines)


def key(name):
    return step("input", f"key {name}")


def condition(*lines):
    return step("assert", *lines)


def assign(name, expression):
    return step("apply", f'"{name}" = {expression}')


def amount(outfit, expected):
    return f'"outfit (flagship installed): {outfit}" == {expected}'


def attribute(name):
    return f'"flagship attribute: {name}"'


def select_item(outfit, display_name):
    # El panel busca el nombre visible. Un fragmento ASCII permite usar las
    # teclas del motor de pruebas incluso cuando el nombre lleva tilde.
    search = SHOP_SEARCHES.get(outfit.split()[-1])
    for text in ("mamparos", "condensadores", "asistente", "brecha"):
        if text in display_name.lower():
            search = text
            break
    if not search:
        search = max(re.findall(r"[a-z0-9]+", display_name.split()[-1].lower()), key=len)
    return key("f") + "".join(key("Space" if char == " " else char) for char in search) + key("Return")


def scenario(name, body):
    return f'test "Audit {name}"\n\tstatus active\n\tsequence\n' + body + step(f'debug "AUDIT_OK_{name}"')


def pilot(name, model, outfits="", escorts=(), port=PORT, fuel=1000000, crew=1):
    system = MARKETS.get(port, SYSTEM)
    fixture = f'''test-data "{name} Pilot"
	category savegame
	contents
		pilot Prueba Balance
		date 16 11 3013
		system "{system}"
		planet "{port}"
		clearance
		"reputation with"
			"BSG Colonial" 40
			"BSG Cylon" 40
		conditions
			"balance piloto {name}"
		account
			credits 50000000
			score 400
		visited "{system}"
'''
    for index, ship in enumerate(((model, outfits), *escorts), 1):
        ship, fitted = ship if isinstance(ship, tuple) else (ship, "")
        fixture += f'''\t\tship "{ship}" "{ship}"
			name "Balance {index}"
			system "{system}"
			planet "{port}"
			hull 1000000
			shields 1000000
			fuel {fuel}
			crew {crew if index == 1 else 1}
'''
        if fitted:
            fixture += "".join(f"\t\t{line}\n" for line in fitted.splitlines())
    return fixture, step(f'inject "{name} Pilot"') + key("l") * 2


def launch():
    return (step("label salida") + key("d") + key("Return")
            + step("apply", '"balance despegue" += 1')
            + step("branch salida", '"balance despegue" < 12', 'has "flagship landed"')
            + condition('not "flagship landed"'))


def tabulate(repo):
    with (repo / "docs/outfits_expansion/catalogo.csv").open(encoding="utf-8", newline="") as handle:
        catalog = list(csv.DictReader(handle))
    with (repo / "docs/outfits_expansion/balance.csv").open(encoding="utf-8", newline="") as handle:
        builds = {line["outfit"]: line for line in csv.DictReader(handle)}
    return [(record, builds[record["id"]]) for record in catalog]


def refit_outfits(repo, model, removed):
    """Copia los outfits de fábrica salvo la pieza que se sustituye."""
    from collections import Counter

    owned = Counter()
    sequence = []
    for data in sorted((repo / "data").glob("*.txt")):
        entries = []
        for line in data.read_text(encoding="utf-8").splitlines():
            if line and not line[0].isspace():
                header, *rest = shlex.split(line, comments=True) or ("",)
                if header == "ship" and rest and rest[0] == model and len(rest) == 1:
                    entries.append([])
                elif entries:
                    sequence.extend(entries)
                    entries = []
            elif entries:
                entries[-1].append(line)
        sequence.extend(entries)
    for block in sequence:
        inside = False
        for line in block:
            if not line.strip():
                continue
            if not line.startswith("\t\t"):
                inside = shlex.split(line.strip(), comments=True) == ["outfits"]
            elif inside:
                name, *quantity = shlex.split(line.strip(), comments=True)
                owned[name] += int(quantity[0]) if quantity else 1
    if removed:
        assert owned[removed] > 0, (model, removed)
        owned[removed] -= 1
    assert owned, model
    return ("\toutfits\n"
            + "".join(f'\t\t"{item}" {count}\n' for item, count in owned.items() if count > 0))


def outfit_metric(record):
    if record["id"].split()[-1] in METRICS:
        return METRICS[record["id"].split()[-1]]
    name, value = record["atributos"].split(" | ", 1)[0].rsplit(" ", 1)
    return name, int(Decimal(value) * 1000)


def purchase_fixture(repo, case, record, build, *, model=None, removed=None, escorts=(), extra="", market=False,
                     fuel=1000000):
    item, license_name = record["id"], record["licencia"]
    model = model or build["casco"]
    removed = build["retirado"] if removed is None else removed
    refit = refit_outfits(repo, model, removed) if removed else ""
    port = record["puertos"].split(" | ")[0] if market else PORT
    start, entry = pilot(case, model, refit, escorts, port, fuel)
    attr, delta = outfit_metric(record)
    attr_cond = attribute(attr)
    buy = (condition(amount(item, 0), f'has "flagship model: {model}"', f'has "balance piloto {case}"')
           + assign("balance antes", attr_cond) + assign("balance saldo inicial", "credits")
           + key("o") + select_item(item, record["nombre"]))
    if license_name:
        buy += (condition(f'not "license: {license_name}"') + key("b")
                + condition(amount(item, 0), 'credits == "balance saldo inicial"')
                + key("Return") + step("apply", f'set "license: {license_name}"'))
    buy += key("b") + condition(amount(item, 1), f'{attr_cond} == "balance antes" + {delta}',
                                f'credits == "balance saldo inicial" - {record["precio"]}')
    buy += assign("balance despues", attr_cond) + assign("balance saldo compra", "credits")
    buy += step('debug "Compra confirmada"')
    if extra:
        end = extra
    else:
        end = (key("s") + condition(amount(item, 0), f'{attr_cond} == "balance antes"',
                                    'credits > "balance saldo compra"')
               + assign("balance saldo venta", "credits") + step('debug "Venta confirmada"') + key("Escape") + launch())
    stock = "" if market else HARNESS.format(outfit=item)
    return stock + start + scenario(case, entry + buy + end)


def native(args, case, fixture, *, config=None, filename=None, timeout=None):
    config = config or args.out / case
    plugin = config / "plugins/zz-OutfitAudit/data"
    plugin.mkdir(parents=True, exist_ok=True)
    repo_link = config / "plugins/Battlestar-Cyrannus"
    if not repo_link.is_symlink():
        repo_link.symlink_to(args.repo, target_is_directory=True)
    (plugin / f"{filename or case}.txt").write_text(fixture, encoding="utf-8")
    prefs = (args.source / "tests/integration/config/preferences.txt").read_text(encoding="utf-8")
    (config / "preferences.txt").write_text(prefs + '\n"window size" 900 650\n', encoding="utf-8")
    log = config / f"{case}.log"
    env = {**os.environ, "SDL_VIDEODRIVER": "offscreen", "ALSOFT_DRIVERS": "null",
           "LIBGL_ALWAYS_SOFTWARE": "1", "LP_NUM_THREADS": "1", "XDG_CACHE_HOME": str(config / "cache")}
    command = [str(args.engine), "-r", str(args.resources), "-c", str(config), "--rng-seed", str(args.seed),
               "--tq-threads", "2", "--test", f"Audit {case}"]
    # Las zonas seleccionables de la tienda se construyen al dibujar el panel.
    if '\n\t\t\tkey o\n' in fixture:
        command.append("--debug")
    try:
        with log.open("w", encoding="utf-8") as stream:
            outcome = subprocess.run(command, env=env, stdout=stream, stderr=subprocess.STDOUT,
                                     timeout=timeout or args.timeout, check=False)
    except subprocess.TimeoutExpired:
        with log.open("a", encoding="utf-8") as stream:
            stream.write(f"\nAUDIT_BLOCKED_{case}: tiempo límite del proceso\n")
        return "BLOCKED", log
    if outcome.returncode < 0:
        with log.open("a", encoding="utf-8") as stream:
            stream.write(f"\nAUDIT_BLOCKED_{case}: señal {-outcome.returncode}\n")
        return "BLOCKED", log
    output = log.read_text(encoding="utf-8", errors="replace")
    if outcome.returncode or f"AUDIT_OK_{case}" not in output.splitlines():
        return "FAIL", log
    return "PASS", log


def catalog_case(args, index, record, build):
    case = f"tienda-{index:02d}"
    status, log = native(args, case, purchase_fixture(args.repo, case, record, build, market=True))
    print(f"{status} {case} {record['id']}", flush=True)
    return case, record["id"], build["casco"], status, str(log.relative_to(args.out))


def industrial_case(args, index, record, build):
    case = f"industrial-{index:02d}"
    item = record["id"]
    maximum = int(build["maximo"])
    middle = maximum // 2
    space = attribute("outfit space")
    cargo = attribute("cargo space")
    seq = assign("balance espacio con uno", space) + assign("balance bodega con uno", cargo)
    for count in range(2, maximum + 2):
        seq += key("b") + key("Return")
        if count in {2, middle, maximum, maximum + 1}:
            expected = min(count, maximum)
            seq += condition(amount(item, expected), f"{space} >= 0", f"{cargo} >= 0")
            if count <= maximum:
                seq += assign(f"balance espacio {count}", space) + assign(f"balance bodega {count}", cargo)
                seq += step(f'debug "Cantidad instalada: {count}"')
    seq += key("Escape") + launch() + condition(amount(item, maximum))
    status, log = native(args, case, purchase_fixture(args.repo, case, record, build, market=True, extra=seq))
    print(f"{status} {case} {item}", flush=True)
    return case, item, build["casco"], status, str(log.relative_to(args.out))


def shop_batch(args, group, entries):
    fixtures = []
    checks = []
    prepare = ""
    for serial, (index, (record, build)) in enumerate(entries):
        case = f"tienda-{index:02d}"
        data = purchase_fixture(args.repo, case, record, build, market=True)
        header = f'test "Audit {case}"\n\tstatus active\n\tsequence\n'
        seed, seq = data.split(header)
        fixtures.append(seed)
        prepare += step(f'inject "{case} Pilot"')
        seq = seq.removeprefix(step(f'inject "{case} Pilot"') + key("l") * 2)
        seq = seq.replace("label salida\n", f"label salida-{case}\n").replace(
            "branch salida\n", f"branch salida-{case}\n")
        enter = key("Escape") + key("l") + key("Left") + key("Down") + key("l") if serial else key("l") * 2
        checks.append(enter + seq)
    fixture = "".join(fixtures) + scenario(group, prepare + "".join(checks))
    status, log = native(args, group, fixture, timeout=args.timeout + 15 * len(entries))
    markers = set(log.read_text(encoding="utf-8", errors="replace").splitlines())
    results = []
    for index, (record, build) in entries:
        case = f"tienda-{index:02d}"
        outcome = "PASS" if status == "PASS" and f"AUDIT_OK_{case}" in markers else "BLOCKED"
        print(f"{outcome} {case} {record['id']}", flush=True)
        results.append((case, record["id"], build["casco"], outcome, str(log.relative_to(args.out))))
    if status != "PASS":
        print(f"{status} {group}: {log.relative_to(args.out)}", flush=True)
    return results


def verify_motor(args, parser):
    sha = subprocess.check_output(["git", "-C", args.source, "rev-parse", "HEAD"], text=True).strip()
    if sha != MOTOR_SHA:
        parser.error(f"Se requiere el SHA oficial de Endless Sky {APP_VERSION}, se obtuvo {sha}")
    version = subprocess.check_output([args.engine, "--version"], text=True, stderr=subprocess.STDOUT)
    # La AppImage concatena el identificador de compilación y la versión.
    if not re.search(r"0\.11\.4(?:\.0)?$", version.strip().splitlines()[0]):
        parser.error(f"Se requiere Endless Sky {APP_VERSION}, se obtuvo {version.strip()}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repo", "engine", "resources", "source", "out"):
        default = REPO if name == "repo" else None
        parser.add_argument(f"--{name}", type=lambda p: Path(p).absolute(), required=default is None, default=default)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--timeout", type=float, default=95)
    parser.add_argument("--historical", type=lambda p: Path(p).absolute(), help="Checkout preexpansión para guardados antiguos")
    parser.add_argument("--case", action="append", metavar="ID")
    args = parser.parse_args()
    verify_motor(args, parser)
    args.out.mkdir(parents=True, exist_ok=True)
    from flujos import argos, capture, deck_cycles, ftl, incompatible, legacy_carrier, transfer

    entries = tabulate(args.repo)
    jobs = {f"tienda-{index:02d}": (catalog_case, index, *row) for index, row in enumerate(entries, 1)}
    records = {record["id"]: (record, build) for record, build in entries}
    for side, model in (("colonial", "Colonial Glaive"), ("cylon", "Cylon Spectre")):
        jobs[f"argos-{side}"] = (argos, side, *records[ARGOS])
        jobs[f"argos-ciclos-{side}"] = (deck_cycles, side, *records[ARGOS])
        jobs[f"argos-sin-toma-{side}"] = (incompatible, model, side, records[ARGOS][0])
        if args.historical:
            jobs[f"argos-antiguo-{side}"] = (legacy_carrier, side, records[ARGOS][0])
    jobs["argos-captura"] = (capture,)
    jobs["argos-traspaso"] = (transfer, *records[ARGOS])
    for config in ("fabrica", "auxiliar", "ascua"):
        jobs[f"ftl-{config}"] = (ftl, config)
    jobs["ftl-ascua-comprado"] = (ftl, "ascua-comprado", *records[ASCUA])
    for begin in range(1, len(entries) + 1, 5):
        label = f"lote-{begin:02d}"
        jobs[label] = (shop_batch, label, list(enumerate(entries[begin - 1:begin + 4], begin)))
    for index, (record, build) in enumerate(entries, 1):
        if record["faccion"] == "Industrial" and build["maximo"].isdigit() and int(build["maximo"]) > 1:
            jobs[f"industrial-{index:02d}"] = (industrial_case, index, record, build)
    groups = {
        "AR-01": ("argos-colonial", "argos-cylon"),
        "AR-02": ("argos-sin-toma-colonial", "argos-sin-toma-cylon"),
        "AR-03": ("argos-colonial", "argos-cylon"),
        "AR-04": ("argos-colonial", "argos-cylon"),
        "AR-05": ("argos-traspaso",),
        "AR-06": ("argos-captura",),
        "AR-11": ("argos-ciclos-colonial", "argos-ciclos-cylon"),
        "AS-04": ("ftl-fabrica", "ftl-auxiliar", "ftl-ascua", "ftl-ascua-comprado"),
        "RG-03": ("argos-antiguo-colonial", "argos-antiguo-cylon"),
        "RG-04": tuple(name for name in jobs if name.startswith("lote-")),
        "RG-05": tuple(name for name in jobs if name.startswith("industrial-")),
    }
    selected = args.case or [name for name in jobs if not name.startswith("tienda-")]
    requested = dict.fromkeys(name for case in selected for name in groups.get(case, (case,)))
    if missing := set(requested) - set(jobs):
        parser.error(f"Casos desconocidos o que requieren --historical: {', '.join(sorted(missing))}")
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        pending = [pool.submit(fn, args, *values) for fn, *values in (jobs[case] for case in requested)]
        results = []
        for job in pending:
            result = job.result()
            results.extend(result if isinstance(result, list) else [result])
    with (args.out / "integradas.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("caso", "outfit_id", "casco", "estado", "log"))
        writer.writerows(results)
    return 0 if all(record[3] == "PASS" for record in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
