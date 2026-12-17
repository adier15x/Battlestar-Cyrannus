#!/usr/bin/env python3
"""Cotejo reproducible de inventario, instalación y economía del catálogo."""
import argparse
from collections import defaultdict
import csv
from pathlib import Path
import re
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "electronic_warfare/01_auditoria/herramientas"))
from auditar import files, index, validate_bases, stats

DATA = Path("data/zzzz_equipamiento_especializado.txt")
THUMBNAILS = "outfit/cyrannus_expansion"
THUMBNAIL_REF = re.compile(rf"{THUMBNAILS}/[a-z][a-z0-9_]*")
FORBIDDEN = re.compile(r"\b(?:com[uú]n|comunes|rar[oa]s?|rare|uncommon|legendari[oa]s?|legendary|"
                       r"[ée]pic[oa]s?|epic|m[ií]tic[oa]s?|mythic|ex[oó]tic[oa]s?|exotic|tier)\b", re.I)
CATEGORIES = {"Systems", "Power", "Shields", "Turrets", "Hand to Hand"}
HANGARS = {"Colonial Battlestar", "Cylon Basestar"}
CAPS = {"outfit space", "cargo space", "weapon capacity", "engine capacity", "turret mounts", "gun ports",
        "bsg computer capacity", "bsg ew control channel", "bsg ew power channel", "bsg ew defense channel",
        "bsg ew sensor channel", "bsg ew emitter channel", "bsg hangar service capacity", "fuel capacity"}
FIELDS = ("mass", "hull", "shields", "required crew", "bunks", "fuel capacity", "cargo space",
          "outfit space", "weapon capacity", "turret mounts", "bsg computer capacity", "energy capacity")
BASE_FIELDS = ("velocidad", "aceleracion", "giro", "energia_regimen_s", "calor_regimen_s", "capacidad_termica_relativa")
SAMPLE = {
    "Cerbero": "Colonial Glaive", "Itaca": "Cylon Liche", "Fenix": "Colonial Vanir",
    "Trama": "Cylon Spectre", "Banco de condensadores Atlas": "Colonial Halberd",
    "Ascua": "Colonial Rhino", "estiba Remos": "Accord Engineering Tender",
    "sales Caldera": "Accord Engineering Tender", "cubierta Argos": "Colonial Battlestar",
    "fase Umbral": "Cylon Hel", "crucero Nereo": "Colonial Raptor",
    "Asistente de puente": "Cylon Heavy Raider", "transito Heliostato": "Accord Engineering Tender",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def writer(path, columns, rows):
    with path.open("w", encoding="utf-8", newline="") as out:
        result = csv.writer(out, lineterminator="\n")
        result.writerow(columns)
        result.writerows(rows)


def thumbnail_paths(catalog, repo):
    references = {row["miniatura"] for row in catalog}
    require(len(references) == len(catalog), "Hay rutas de miniaturas compartidas")
    paths = set()
    for reference in sorted(references):
        require(THUMBNAIL_REF.fullmatch(reference), f"Ruta de miniatura inválida: {reference}")
        for suffix, size in ((".png", 180), ("@2x.png", 360)):
            path = Path("images", reference + suffix)
            require((repo / path).is_file(), f"Miniatura inexistente: {path}")
            with (repo / path).open("rb") as image:
                header = image.read(29)
            require(len(header) == 29 and header[:16] == b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR"
                    and struct.unpack(">IIBB", header[16:26]) == (size, size, 8, 6),
                    f"Se esperaba un PNG RGBA de {size} × {size}: {path}")
            paths.add(path)
    return paths


def installed_attributes(before, outfit, count):
    result = before.copy()
    for key, value in outfit.use_stats().items():
        result[key] = result.get(key, 0) + count * value
    return result


def legal(before, outfit, count):
    after = installed_attributes(before, outfit, count)
    if any(after.get(key, 0) < -1e-6 for key in CAPS & outfit.attrs.keys()):
        return False
    if "required crew" in outfit.attrs:
        minimum = 0 if after.get("automaton", 0) else 1
        if not minimum <= after.get("required crew", 0) <= before.get("bunks", 0):
            return False
    return True


def candidate(ship, outfit, outfits):
    attr = ship.effective
    if legal(attr, outfit, 1):
        return attr, ""
    for old in ship.gear:
        previous = outfits.get(old)
        if not previous or not any(previous.attrs.get(key, 0) < 0 and outfit.attrs.get(key, 0) < 0
                                   for key in CAPS):
            continue
        released = installed_attributes(attr, previous, -1)
        if legal(released, outfit, 1):
            return released, old
    return None


def metrics(a, gear, outfits):
    loaded = stats(a, gear, outfits)
    mass = a.get("mass", 1)
    inertial = mass / (1 + a.get("inertia reduction", 0))
    drag = a.get("drag", 1) / (1 + a.get("drag reduction", 0))
    return [a.get(field, 0) for field in FIELDS] + [
        60 * a.get("thrust", 0) / (drag or 1),
        3600 * a.get("thrust", 0) * (1 + a.get("acceleration multiplier", 0)) / inertial,
        60 * a.get("turn", 0) * (1 + a.get("turn multiplier", 0)) / inertial,
        60 * (a.get("energy generation", 0) - a.get("energy consumption", 0)),
        loaded["max heat generation"], mass + a.get("heat capacity", 0),
    ]


def rows_for_balance(ships, local_hulls, all_outfits, catalog):
    for row in catalog:
        name = row["id"]
        outfit = all_outfits[name]
        faction = row["faccion"]
        candidates = []
        preferred = next((hull for word, hull in SAMPLE.items() if word in name), None)
        for ship in ships.values():
            if ship.id not in local_hulls or ship.exclusions:
                continue
            if faction != "Industrial" and not ship.model.startswith(faction + " ") and name != "BSG Colonial Bancada de servicio de cubierta Argos":
                continue
            if outfit.meta["category"] == "Shields" and ship.effective.get("shields", 0) <= 0:
                continue
            if outfit.attrs.get("required crew", 0) < 0 and ship.effective.get("required crew", 0) <= 1:
                continue
            if name.startswith("BSG Industrial") and (
                ship.chassis.meta.get("category") not in {"Utility", "Transport", "Light Freighter", "Heavy Freighter"}
                or ship.effective.get("cargo space", 0) < 12
            ):
                continue
            fit = candidate(ship, outfit, all_outfits)
            if fit:
                prior, old = fit
                candidates.append((ship.id != preferred, bool(old), bool(ship.base), -ship.effective.get("outfit space", 0), ship.id,
                                   ship, prior, old))
        require(candidates, "No hay una configuración legal y útil para " + name)
        _, _, _, _, ident, ship, prior, old = min(candidates, key=lambda tup: tup[:5])
        count_limit = 0
        if outfit.meta["category"] != "Hand to Hand":
            while count_limit < 1000 and legal(prior, outfit, count_limit + 1):
                count_limit += 1
            require(count_limit < 1000 and count_limit > 0, "Equipo sin límite de montaje: " + name)
            if row["canal"]:
                require(count_limit == 1, f"El canal permite {count_limit} unidades de {name} en {ident}")
        gear = ship.gear.copy()
        if old:
            gear[old] -= 1
        gear[name] += 1
        with_new = installed_attributes(prior, outfit, 1)
        values = [str(round(value, 3)) for pair in zip(metrics(ship.effective, ship.gear, all_outfits),
                                                      metrics(with_new, gear, all_outfits)) for value in pair]
        yield [name, ident, old, str(count_limit) if count_limit else "una asignación por tripulante",
               len(candidates), *values]


def prior_inventory(vanilla, local, target):
    markets, rewards = defaultdict(set), defaultdict(set)
    groups, overrides = defaultdict(list), 0
    vanilla_ids = {node.t[1] for node in vanilla if node.t[0] == "outfit" and len(node.t) > 1}
    for node in local:
        kind, *args = node.t
        if not args:
            continue
        if kind == "outfitter":
            for entry in node.children:
                if entry.t[0] not in {"remove", "add"}:
                    markets[entry.t[0]].add(args[0])
        if kind == "outfit":
            groups[args[0]].append(node)
        if kind in {"mission", "event"}:
            stack = list(node.children)
            while stack:
                entry = stack.pop()
                if entry.t[0] == "outfit" and len(entry.t) >= 3:
                    rewards[entry.t[1]].add(args[0])
                stack.extend(entry.children)
    inventory = []
    for name, definitions in sorted(groups.items()):
        meta = {ch.t[0]: ch.t[1] for node in definitions for ch in node.children if len(ch.t) > 1}
        license_refs = {entry.t[0] for node in definitions for ch in node.children if ch.t[0] == "licenses" for entry in ch.children}
        custom = {entry.t[0] for node in definitions for entry in node.children if entry.t[0].startswith("bsg ")}
        category = meta.get("category", "")
        override = name in vanilla_ids or len(definitions) > 1
        overrides += override
        disposition = ("licencia" if category == "Licenses" else "oferta" if markets[name] else "referencias de misión"
                       if rewards[name] else "objeto no vendido en una tienda raíz")
        inventory.append([name, category, disposition, "sí" if override else "", "; ".join(n.site for n in definitions),
                          meta.get("thumbnail", ""), "; ".join(sorted(markets[name])), "; ".join(sorted(license_refs)),
                          "; ".join(sorted(custom)), "; ".join(sorted(rewards[name]))])
    writer(target, ("id", "categoria", "tipo", "redefinicion", "definiciones", "miniatura", "tiendas",
                    "licencias", "capacidades_bsg", "referencias_de_mision"), inventory)
    print(f"Inventario base: {len(inventory)} IDs locales, {sum(map(len, groups.values()))} definiciones, "
          f"{overrides} IDs con redefinición o coincidencia vanilla.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("base", "repo", "resources", "engine", "out"):
        parser.add_argument("--" + key, type=lambda text: Path(text).resolve(), required=True)
    parser.add_argument("--base-actual", type=lambda text: Path(text).resolve(),
                        help="Comprueba el contrato del catálogo sobre una revisión posterior a la PR #20")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    data = args.repo / DATA
    for path in (data, *HERE.glob("*.md"), HERE / "catalogo.csv"):
        require(not FORBIDDEN.search(path.read_text(encoding="utf-8")), f"Terminología de clasificación prohibida: {path.name}")
    with (HERE / "catalogo.csv").open(encoding="utf-8", newline="") as handle:
        catalog = list(csv.DictReader(handle))
    expected = {"data": {DATA}, "images": thumbnail_paths(catalog, args.repo), "sounds": set()}
    require(not (args.base / DATA).exists(), "La revisión base ya contiene la expansión")
    reference = args.base_actual or args.base
    for directory, added in expected.items():
        before = {path.relative_to(reference) for path in (reference / directory).rglob("*") if path.is_file()}
        after = {path.relative_to(args.repo) for path in (args.repo / directory).rglob("*") if path.is_file()}
        require(after - before == (set() if args.base_actual else added), f"Archivos no previstos en {directory}")
        require(not (before - after), f"Se han eliminado fuentes de {directory}")
        for path in before:
            if not args.base_actual or path != DATA:
                require((reference / path).read_bytes() == (args.repo / path).read_bytes(), f"Cambio ajeno: {path}")

    vanilla, before, after = files(args.resources, False), files(args.base, True), files(args.repo, True)
    old_equipment, _, _, _ = index(vanilla + before)
    _, local_hulls, _, _ = index(before)
    equipment, ships, _, groups = index(vanilla + after)
    validate_bases(ships, equipment)
    names = {row["id"] for row in catalog}
    expansion_nodes = [node for node in after if node.site.startswith(DATA.as_posix() + ":")]
    declared = [node.t[1] for node in expansion_nodes if node.t[0] == "outfit"]
    require(len(names) == len(catalog) == len(declared) == 30 and set(declared) == names
            and names.isdisjoint(old_equipment), "Definiciones nuevas distintas del catálogo")
    if not args.base_actual:
        require(set(equipment) - set(old_equipment) == names, "La PR histórica añadió otros outfits")
    require(sum(row["concepto_propio"] == "sí" for row in catalog) == 8, "Conceptos propios inesperados")
    configured_hangars = {ship.id for ship in ships.values() if ship.chassis.attrs.get("bsg hangar service capacity", 0) > 0}
    require(configured_hangars == HANGARS, f"Portanaves habilitados inesperados: {configured_hangars}")
    require(all("Fighter" in ships[hull].bays for hull in HANGARS), "Un titular de la toma carece de bahías de cazas")
    require(all(not names.intersection(ship.gear) for ship in ships.values()), "Hay instalaciones de fábrica nuevas")

    with TemporaryDirectory(prefix="cyrannus-catalogo-") as temp:
        config = Path(temp)
        (config / "plugins").mkdir()
        (config / "plugins/Battlestar-Cyrannus").symlink_to(args.repo, target_is_directory=True)
        prefix = [str(args.engine), "-r", str(args.resources), "-c", str(config)]
        outcome = subprocess.run([*prefix, "--outfits", "--sales"], capture_output=True, text=True, check=True, timeout=60)
        (args.out / "ventas-motor.csv").write_text(outcome.stdout, encoding="utf-8")
        sales = {row[0]: row[1:] for row in csv.reader(outcome.stdout.splitlines()) if row}
        outcome_ships = subprocess.run([*prefix, "--ships", "--loaded", "--variants"],
                                       capture_output=True, text=True, check=True, timeout=60)
        native_ships = {row["model"]: row for row in csv.DictReader(outcome_ships.stdout.splitlines())}
        for hull in HANGARS:
            require(int(native_ships[hull]["fighter bays"]) > 0, f"El motor no reconoce bahías en {hull}")
    shop_db = {}
    for node in expansion_nodes:
        if node.t[0] == "planet":
            require(any(old.t == node.t for old in before), f"Puerto de venta inexistente: {node.t[1]}")
            shop_db.setdefault(node.children[0].t[2], set()).add(node.t[1])
    conditional = {node.t[1]: node for node in after if node.t[0] == "outfitter"
                   and any(child.t == ["to", "sell"] or child.t == ["to sell"] for child in node.children)}
    supplemental = []
    for row in catalog:
        item = equipment[row["id"]]
        require(item.meta["category"] in CATEGORIES and item.meta["category"] == row["categoria"], row["id"])
        require(item.meta["cost"] == float(row["precio"]) and item.meta["thumbnail"] == row["miniatura"], row["id"])
        markets = sales.get(row["id"], [])
        primary = [market for market in markets if market in shop_db]
        require(len(primary) == 1 and shop_db[primary[0]] == set(row["puertos"].split(" | ")),
                f"Stock/puerto original inesperado: {row['id']}")
        for market in set(markets) - set(primary):
            require(args.base_actual is not None and market in conditional,
                    f"Taller adicional sin condiciones: {row['id']} ({market})")
            supplemental.append((row["id"], market, conditional[market].site))
        require(item.licenses == ({row["licencia"]} if row["licencia"] else set()), "Licencia distinta del catálogo")
        if row["licencia"]:
            grant = '"license: ' + row["licencia"] + '"'
            require(any(grant in (args.base / node.site.split(":")[0]).read_text(encoding="utf-8")
                        for node in groups["mission"] if node.site.startswith("data/zz_cyrannus_licenses16.txt:")),
                    f"Ruta de licencia ausente: {row['id']}")

    prior_inventory(vanilla, before, args.out / "inventario-previo.csv")
    compare = ("outfit", "casco", "retirado", "maximo", "cascos_posibles") + tuple(
        f"{stat}_{stage}" for stat in (*FIELDS, *BASE_FIELDS) for stage in ("base", "con_equipo"))
    writer(args.out / "balance.csv", compare, rows_for_balance(ships, local_hulls, equipment, catalog))
    if supplemental:
        writer(args.out / "ventas-condicionales.csv", ("outfit", "taller", "fuente"), supplemental)
    print("PASS catálogo, recursos, licencias, stock y compatibilidad de 30 configuraciones.")


if __name__ == "__main__":
    main()
