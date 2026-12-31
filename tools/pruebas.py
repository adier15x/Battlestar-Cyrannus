"""Controles negativos y comparación del instalador con git archive."""
import csv
import shlex
import sys
import zipfile
from collections import Counter, deque
from decimal import Decimal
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


def check_mounts():
    """Comprueba que el ajuste conserve los equipos, su orden y la boca relativa."""
    reference = "953ad5befefe6221e77db1ade24914f56d4f566f"
    moved = scaled = 0
    for path in pkg.FLIGHT_DATA:
        original = pkg.git("show", reference + ":" + path).decode().splitlines()
        actual = deque(pkg.git("show", "HEAD:" + path).decode().splitlines())
        anchors = set()
        factor = Decimal(1)
        for line in original:
            current = actual.popleft()
            if line and not line[0].isspace():
                anchors.clear()
                factor = Decimal(1)
            if current == line and '"hardpoint sprite" "hardpoint/cyrannus/' in line:
                # Solo se admite una escala uniforme como hija del sprite.
                if actual and actual[0].startswith('\t\t\t"scale" '):
                    _, value = shlex.split(actual.popleft())
                    factor = Decimal(value)
                    if not Decimal("0.75") <= factor <= Decimal("1.25"):
                        raise AssertionError(f"Escala fuera del intervalo revisado en {path}")
                    scaled += 1
                continue
            if line.startswith('\t"turret" '):
                before, after = shlex.split(line), shlex.split(current)
                x, y = map(Decimal, after[1:3])
                if (x, y) in anchors or after[0] != "turret" or before[3:] != after[3:]:
                    raise AssertionError(f"Puerto duplicado o arma cambiada en {path}: {current}")
                anchors.add((x, y))
                moved += current != line
            elif line.startswith('\t\t"hardpoint offset" ') and factor != 1:
                expected = [Decimal(v) * factor for v in shlex.split(line)[1:]]
                key, *values = shlex.split(current)
                if key != "hardpoint offset" or list(map(Decimal, values)) != expected:
                    raise AssertionError(f"Boca desalineada en {path}: {current}")
            elif current != line:
                raise AssertionError(f"Cambio ajeno a los montajes en {path}: {current}")
        if actual:
            raise AssertionError(f"Contenido adicional en {path}")
    if (moved, scaled) != (405, 29):
        raise AssertionError(f"Cobertura de anclajes o escalas incorrecta: {moved}, {scaled}")


def check_engines():
    """Valida el archivo de superposición y limita su alcance a efectos y anclajes."""
    styles = {f"effect/cyrannus/motores/{style}" for style in pkg.ENGINE_STYLES}
    definition = pkg.git("show", "HEAD:" + pkg.ENGINE_DATA).decode()
    ships = {}
    for line in definition.splitlines():
        parts = shlex.split(line, comments=True)
        if not parts:
            continue
        key, *values = parts
        if key == "ship":
            name, = values
            assert name not in ships
            ships[name] = points = Counter()
            positions = set()
            continue
        points[key] += 1
        if key in {"engine", "reverse engine", "steering engine"}:
            x, y, zoom = map(Decimal, values)
            assert zoom > 0 and (x, y) not in positions, (name, line)
            positions.add((x, y))
        elif key in {"flare sprite", "reverse flare sprite", "steering flare sprite"}:
            assert len(values) == 1 and values[0] in styles
        elif key in {"frame rate", "scale"}:
            assert len(values) == (2 if key == "scale" else 1)
            assert all(Decimal(v) > 0 for v in values)
        elif key == "angle":
            assert values in (["-90"], ["90"])
        else:
            assert key in {"left", "right", "attributes"} and not values
    for name, points in ships.items():
        assert points["attributes"] == points["flare sprite"] == points["steering flare sprite"] == 1
        assert points["engine"] > 0 and points["steering engine"] == points["angle"] == 4
        assert points["left"] == points["right"] == 2
        assert points["scale"] == points["frame rate"] == 2 + points["reverse flare sprite"]
        spare = int(name in {"Colonial Defender", "Colonial Valkyrie"})
        assert points["reverse engine"] == 2 * (points["reverse flare sprite"] + spare)
    assert len(ships) == 199 and sum(p["engine"] for p in ships.values()) == 516
    assert sum(p["reverse flare sprite"] for p in ships.values()) == 10


def main(installer, source):
    check_mounts()
    check_engines()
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
    # Verificar los datos de campaña y los de montaje sin perder ninguna protección.
    for path in pkg.CAMPAIGN_DATA.keys() | pkg.FLIGHT_DATA.keys():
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
    for path in images.keys() | pkg.engine_assets().keys():
        missing = current.copy()
        del missing[path]
        must_fail(pkg.select, missing, base, retired)
        must_fail(pkg.select, {**current, path: base.get(path, "alterado")}, base, retired)
    for path in (pkg.ENGINE_DIR+"colonial+8.png", pkg.FLIGHT_INDEX, pkg.FLIGHT_DIR+"extra@2x.png", pkg.FLIGHT_DOCS+"extra.txt"):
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
        "data": 575955,
        "docs": 13819,
        "images/_menu": 8983442,
        "images/effect": 9670531,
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
        "raíz": 240955,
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
