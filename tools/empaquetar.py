"""Crea y verifica la distribución española con los blobs de un commit de Git."""
import argparse
import csv
import hashlib
import io
import re
import subprocess
import tempfile
import unicodedata
import zipfile
from collections import Counter
from functools import cache
from pathlib import Path

BASE = "4fc5e5934e7ffc3a0c573cb53dbde15c3d81720c"
# Cambios revisados de energía, sensores y textos de la campaña española.
CAMPAIGN_DATA = {
    "data/campaign_development.txt": "8060c7c25f325cedac7aa554bdc611a0bdcd51ef",
    "data/changing_front.txt": "f63614ffe87859267aa5cacf81fa25df1d3e2010",
    "data/custody_salvage.txt": "ab41230e018c17187d38d18db7c1ccacbea61c82",
    "data/industry_missions.txt": "ae2c27b8709dab9db1c445e7b6c81c2cbc332098",
    "data/lost_routes.txt": "8a32bae65af02bf668c0b14c4bb545617cc27450",
    "data/operation_meridian.txt": "b49ef565aad4a2fd46d5189733ccc343bf0b628e",
    "data/siege_of_ragnar.txt": "7097227928227792e1de0eecdd32b81d12acfe3b",
    "data/the_undertow.txt": "19a3dbf3d95139de9ce410a6242a7de2d6b73b9d",
    "data/tylium_run.txt": "91465b58357137f3f13492e2c7d5964b553da7a7",
    "data/undertow_prelude.txt": "58f6ee5200e7ef47ab9b301bfbf7967c2a5e33a9",
    "data/wayfarer_operations.txt": "01b3196637b30a7af7fa6b7291da4f6000e80474",
    "data/zz_cyrannus_continuity10.txt": "eb03b86426d6a4f3e5cd1b11302d1e00c148818d",
    "data/zz_cyrannus_licenses16.txt": "4f5c04831a677e9b33381a7a12e13730d77c2e9a",
}
ROOT = "Battlestar-Cyrannus"
CREDITS = {
    "docs/arsenal_propio/CREDITOS.md",
    "docs/arsenal_propio/audio.csv",
    "docs/electronic_warfare/01_auditoria/fuentes_historicas.md",
    "docs/electronic_warfare/02_implementacion/CREDITOS_GRAFICOS.md",
    "docs/outfits_expansion/CREDITOS_GRAFICOS.md",
    "docs/zhakor/FUENTES.md",
    "docs/expansion_visual/imagenes.csv",
    "docs/expansion_visual/frontera_y_zhakor/imagenes.csv",
    "docs/expansion_visual/CREDITOS.md",
}
DEV = {".gitattributes", ".gitignore", ".github/workflows/paquete.yml",
       "tools/empaquetar.py", "tools/retiradas.tsv", "tools/pruebas.py",
       "docs/DISTRIBUCION.md"}
FLEET_INDEX = "tools/flotas.tsv"
FLEET_BLOB = "475a6b0829dd44051fd234ab575991d9636f7e5f"
DEV.update({FLEET_INDEX, "docs/FLOTAS.md"})


@cache
def fleet_assets():
    lines = git("cat-file", "blob", FLEET_BLOB).decode().splitlines()
    assets = {path: oid for oid, path in (line.split("\t") for line in lines)}
    if len(assets) != 92:
        raise ValueError("Inventario de flotas incompleto")
    return assets


FLIGHT_INDEX = "tools/vuelo3d.tsv"
FLIGHT_BLOB = "acd67f6fbef388d139b014faf571d1bc2b7c88b8"
FLIGHT_DOCS = "docs/arsenal_propio/torretas/vuelo3d/"
FLIGHT_DIR = "images/hardpoint/cyrannus/"
DEV.update("docs/campaign_evolution/dificultad/" + name for name in (
    "README.md", "campo.txt", "combate.cpp", "ruta.py", "sensores.tsv", "verificar.py", "resumen.tsv",
))
DEV.add(FLIGHT_INDEX)
DEV.update(FLIGHT_DOCS + name for name in (
    "README.md", "PILOTO.md", "__init__.py", "banco42.py", "catalogo.tsv",
    "cañones.tsv", "comparar.py", "ensayo.py", "exportar42.py", "galeria.html",
    "misiles.tsv", "taller.py",
))
RETIREMENTS = "59ab055c6a4fac56402cd7fae5db147b14c7734942f7e997efd93e0d697d9bee"


def git(*args):
    return subprocess.check_output(["git", *args])


def tree(rev):
    result = {}
    for item in git("ls-tree", "-rz", rev).split(b"\0"):
        if not item:
            continue
        meta, raw = item.split(b"\t", 1)
        mode, kind, oid = meta.split()
        if mode not in {b"100644", b"100755"} or kind != b"blob":
            raise ValueError(f"Entrada no regular: {raw!r}")
        result[raw.decode()] = oid.decode()
    return result


def blobs(files):
    # Un proceso para toda la revisión. No usar git archive aquí, aplica export-ignore.
    with subprocess.Popen(["git", "cat-file", "--batch"], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as proc:
        for path in sorted(files):
            oid = files[path]
            proc.stdin.write(oid.encode() + b"\n")
            proc.stdin.flush()
            actual, kind, size = proc.stdout.readline().split()
            data = proc.stdout.read(int(size))
            if (actual.decode() != oid or kind != b"blob" or len(data) != int(size)
                    or proc.stdout.read(1) != b"\n"):
                raise ValueError(f"Blob incompleto: {path}")
            yield path, data
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("Falló git cat-file")


def family(path):
    # ImageFileData.cpp y BlendingMode.h, v0.11.4
    stem = path.removeprefix("images/").rsplit(".", 1)[0]
    stem = stem.removesuffix("@2x").removesuffix("@1x").removesuffix("@sw")
    return re.sub(r"[-+=~^][0-9]*$", "", stem)


def portable(paths):
    seen = set()
    for path in paths:
        key = unicodedata.normalize("NFC", path).casefold()
        if key in seen:
            raise ValueError(f"Colisión: {path}")
        seen.add(key)
        for part in key.split("/"):
            if (not part or part.startswith(".") or part.endswith((" ", "."))
                    or re.search(r'[<>:"\\|?*\x00-\x1f]', part)
                    or re.fullmatch(r"(con|prn|aux|nul|com[1-9]|lpt[1-9])", part.split(".")[0])):
                raise ValueError(f"Ruta no portable: {path}")


@cache
def flight_assets():
    # Leer el índice auditado de Git, incluso al compilar desde otro checkout.
    manifest = git("cat-file", "blob", FLIGHT_BLOB).decode("utf-8")
    images, masters = {}, set()
    for row in csv.DictReader(io.StringIO(manifest), delimiter="\t"):
        stem = FLIGHT_DIR + row["modelo"]
        images[stem + ".png"] = row["normal"]
        images[stem + "@2x.png"] = row["doble"]
        masters.add(FLIGHT_DOCS + "plantas/" + row["maestro"] + ".png")
    if len(images) != 84 or len(masters) != 42:
        raise ValueError("Índice de montajes incompleto")
    return images, masters


def select(files, base, retired):
    if files.get(FLIGHT_INDEX) != FLIGHT_BLOB:
        raise ValueError("Falta o cambió el índice auditado de montajes")
    images, masters = flight_assets()
    if masters - files.keys():
        raise ValueError("Falta un maestro de vuelo")
    if files.get(FLEET_INDEX) != FLEET_BLOB:
        raise ValueError("Falta o cambió el inventario de las flotas")
    fleet = fleet_assets()
    if fleet.keys() & (base.keys() | images.keys()):
        raise ValueError("Colisión con una ruta protegida")
    # Ampliar solo la copia local del inventario. Los extras pasan por las
    # mismas comprobaciones de rutas, retiradas y contenido que la referencia.
    base = base | fleet
    if {p for p in base if p.startswith(FLIGHT_DIR)} != {p for p in images if not p.endswith("@2x.png")}:
        raise ValueError("Los montajes no corresponden a las 42 familias originales")
    # Inventario cerrado. Una ruta nueva exige una decisión incluso dentro de docs.
    unknown = files.keys() - base.keys() - DEV - CREDITS - images.keys() - masters
    if unknown:
        raise ValueError(f"Sin clasificar: {sorted(unknown)}")
    expected = {p: oid for p, oid in base.items() if not p.startswith("docs/")}
    expected.update(images)
    families = {family(p) for p in expected if p.startswith("images/")}
    if retired - families:
        raise ValueError("Familia desconocida en las retiradas")
    expected.update(CAMPAIGN_DATA)
    for path, oid in list(expected.items()):
        if path.startswith("images/") and family(path) in retired:
            if path in files:
                raise ValueError(f"Residuo de familia retirada: {path}")
            del expected[path]
        elif path != "README.md" and files.get(path) != oid:
            raise ValueError(f"Falta o cambió una dependencia protegida: {path}")
    required = expected.keys() | CREDITS
    if required - files.keys():
        raise ValueError(f"Faltan avisos o instrucciones: {sorted(required - files.keys())}")
    portable(required)
    return {p: files[p] for p in sorted(required)}


def category(p):
    return "/".join(p.split("/")[:2]) if p.startswith("images/") else (
        p.split("/")[0] if "/" in p else "raíz")


def build(files, dest):
    hashes = {}
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for path, data in blobs(files):
            entry = zipfile.ZipInfo(f"{ROOT}/{path}", date_time=(1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
            hashes[path] = hashlib.sha256(data).digest()
    sizes = Counter()
    with zipfile.ZipFile(dest) as z, tempfile.TemporaryDirectory() as clean:
        if z.namelist() != [f"{ROOT}/{p}" for p in sorted(files)] or z.testzip():
            raise ValueError("Estructura, orden o CRC incorrectos")
        z.extractall(clean)
        for path, digest in hashes.items():
            if hashlib.sha256((Path(clean)/ROOT/path).read_bytes()).digest() != digest:
                raise ValueError(f"Contenido alterado al extraer: {path}")
            sizes[category(path)] += z.getinfo(f"{ROOT}/{path}").compress_size
    return sizes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("revision", help="Commit explícito del repositorio español")
    parser.add_argument("--salida", type=Path, default=Path("dist"))
    args = parser.parse_args()
    commit = git("rev-parse", "--verify", "--end-of-options", args.revision+"^{commit}").decode().strip()
    files = tree(commit)
    manifest = git("show", commit+":tools/retiradas.tsv")
    if hashlib.sha256(manifest).hexdigest() != RETIREMENTS:
        raise ValueError("Cambió la lista de bajas auditada")
    rows = csv.DictReader(io.StringIO(manifest.decode()), delimiter="\t")
    selected = select(files, tree(BASE), {r["familia"] for r in rows})
    version, = re.findall(r'^version[ \t]+"([0-9]+(?:\.[0-9]+)+)"[ \t]*$',
                          git("show", commit+":plugin.txt").decode(), re.M)
    args.salida.mkdir(parents=True, exist_ok=True)
    archive = args.salida/f"{ROOT}-{version}-ES.zip"
    with tempfile.TemporaryDirectory(dir=args.salida) as tmp:
        dest = Path(tmp)/archive.name
        sizes = build(selected, dest)
        digest = hashlib.sha256(dest.read_bytes()).hexdigest()
        dest.replace(archive)
    checksum = f"{digest}  {archive.name}\n"
    archive.with_suffix(".zip.sha256").write_bytes(checksum.encode())
    print(commit, len(selected), archive.stat().st_size, checksum)
    for cat, size in sorted(sizes.items()):
        print(cat, size)


if __name__ == "__main__":
    main()
