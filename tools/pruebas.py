"""Controles negativos y comparación del instalador con git archive."""
import csv
import sys
import zipfile
from collections import Counter
from pathlib import Path

import empaquetar as pkg


def must_fail(func, *args):
    try:
        func(*args)
    except ValueError:
        return
    raise AssertionError(f"Faltó rechazar el caso de prueba de {func.__name__}")


def index(archive):
    paths = [info.filename for info in archive.infolist() if not info.is_dir()]
    pkg.portable(paths)
    return set(paths)


def main(installer, source):
    base, current = pkg.tree(pkg.BASE), pkg.tree("HEAD")
    with open("tools/retiradas.tsv", encoding="utf-8") as f:
        retired = {row["familia"] for row in csv.DictReader(f, delimiter="\t")}
    selected = pkg.select(current, base, retired)
    for p in ("tools/registro.log", "docs/ensayo.txt", "images/ship/copia.png",
              "data/backup.txt", "dist/salida.zip", "sounds/.cache/audio.wav"):
        must_fail(pkg.select, {**current, p: "nuevo"}, base, retired)
    for p in (pkg.FLEET_INDEX, *pkg.fleet_assets(), "images/ship/bsg_user_glaive@sw@2x.png", "images/_menu/haze-sarifa+3.jpg",
              "data/test_start.txt", "sounds/bc_col_laser.wav", "license_boss_loot.txt"):
        missing = current.copy()
        del missing[p]
        must_fail(pkg.select, missing, base, retired)
        must_fail(pkg.select, {**current, p: "alterado"}, base, retired)
    # Detectar datos anteriores a las correcciones de energía y de campaña.
    for path in pkg.CAMPAIGN_DATA:
        must_fail(pkg.select, {**current, path: base[path]}, base, retired)
        must_fail(pkg.select, {**current, path: "alterado"}, base, retired)
        must_fail(pkg.select, {p: oid for p, oid in current.items() if p != path}, base, retired)
    # Una mezcla de la primera serie y las posteriores debe fallar incluso
    # si el PNG anterior existe y tiene las mismas dimensiones.
    for p in ("images/outfit/cyrannus_arsenal/g2dual_laser_turret.png",
              "images/outfit/cyrannus_arsenal/bsg_heavy_hull_magazine@2x.png",
              "images/outfit/cyrannus_arsenal/cylon_punisher_tube_hull.png"):
        previous = pkg.git("rev-parse", "aa9c43afab216a139a301c1c662f3a48e04a56bd:" + p).decode().strip()
        if previous == selected[p]:
            raise AssertionError(f"Imagen anterior en el instalador: {p}")
        must_fail(pkg.select, {**current, p: previous}, base, retired)
    # Rechazar versiones antiguas, pares incompletos y archivos de desarrollo
    # aunque el nombre o la extensión parezcan correctos.
    images, masters = pkg.flight_assets()
    if not images.keys() <= selected.keys() or masters & selected.keys():
        raise AssertionError("Selección incorrecta de texturas y maestros")
    for path in images:
        missing = current.copy()
        del missing[path]
        must_fail(pkg.select, missing, base, retired)
        must_fail(pkg.select, {**current, path: base.get(path, "alterado")}, base, retired)
    for path in (pkg.FLIGHT_INDEX, pkg.FLIGHT_DIR+"extra@2x.png", pkg.FLIGHT_DOCS+"extra.txt"):
        must_fail(pkg.select, {**current, path: "alterado"}, base, retired)
    must_fail(pkg.portable, ["a/b", "A/B"])
    must_fail(pkg.portable, ["a/../b"])
    must_fail(pkg.portable, ["a/NUL.txt"])
    if pkg.family("images/ship/test+03@sw@2x.png") != "ship/test":
        raise AssertionError("Sufijos incorrectos")

    totals = Counter()
    with zipfile.ZipFile(installer) as player, zipfile.ZipFile(source) as code:
        expected = {f"{pkg.ROOT}/{p}" for p in selected}
        for archive in (player, code):
            diff = index(archive) ^ expected
            if diff:
                raise ValueError(f"Diferencias de rutas: {sorted(diff)}")
        for name in sorted(expected):
            if player.read(name) != code.read(name):
                raise ValueError(f"Diferencia de bytes: {name}")
            totals[pkg.category(name.split("/", 1)[1])] += player.getinfo(name).compress_size

    # Suma de cargas DEFLATE por categoría en el instalador revisado.
    limits = {
        "data": 564789,
        "docs": 13819,
        "images/_menu": 8983442,
        "images/effect": 8187877,
        "images/hardpoint": 330752,
        "images/haze": 17302971,
        "images/icon": 12232,
        "images/land": 2576642,
        "images/outfit": 28301760,
        "images/planet": 8203920,
        "images/portart": 1080568,
        "images/portrait": 637411,
        "images/projectile": 656343,
        "images/scene": 6055160,
        "images/ship": 46845172,
        "images/thumbnail": 4579250,
        "raíz": 240804,
        "sounds": 1353878,
    }
    # Incrementos medidos para las 92 rutas de flotas, independientes de los
    # límites de la campaña, los montajes y los efectos de propulsión.
    limits["data"] += 8063
    limits["raíz"] += 1567
    limits["images/ship"] += 11720782
    limits["images/thumbnail"] += 468756
    for cat, size in sorted(totals.items()):
        if size > limits.get(cat, 0):
            print(f"::warning::Aumento en {cat}: {limits.get(cat, 0)} → {size} bytes")
    print(f"{len(selected)} archivos idénticos, controles negativos superados.")


if __name__ == "__main__":
    main(*sys.argv[1:])
