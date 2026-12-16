#!/usr/bin/env python3
"""Mide las lunas de Cyrannus con el radio orbital de Endless Sky 0.11.4."""
import argparse
from functools import cache
from pathlib import Path
import sys
from typing import NamedTuple

from PIL import Image

DOCS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DOCS / 'living_ports'))
from auditar_puertos import variants
from auditar import parse

MOON_SPRITES = {'planet/folor', 'planet/hoth', 'planet/ilum'}
MAX_PROPORTION = .30
MIN_CLEARANCE = 16


class Measurement(NamedTuple):
    system: str
    moon: str
    distance: float
    proportion: float
    parent_gap: float
    sibling_gap: float


def sprite(body):
    node = body.children_named('sprite')
    return node[-1] if node else None


def orbit(body):
    return float(body.children_named('distance')[-1].tokens[1])


def sprite_name(body):
    node = sprite(body)
    return node.tokens[1] if node else ''


def groups(nodes):
    for system in nodes:
        if system.key != 'system':
            continue
        for parent in system.walk():
            if parent.key != 'object':
                continue
            children = [child for child in parent.children_named('object') if sprite(child)]
            moons = [child for child in children if sprite_name(child) in MOON_SPRITES]
            if moons:
                yield system, parent, children, moons


def radii(root, vanilla):
    catalog = variants((vanilla,)) | variants((root,))

    @cache
    def dimensions(key):
        (scale, _), path = min(catalog[key].items())
        with Image.open(path) as image:
            return image.width / scale, image.height / scale

    def radius(body):
        texture = sprite(body)
        scale = texture.children_named('scale')
        x = float(scale[-1].tokens[1]) if scale else 1.
        y = float(scale[-1].tokens[2]) if scale and len(scale[-1].tokens) > 2 else x
        width, height = dimensions(texture.tokens[1])
        return min(width * x, height * y) / 2

    return radius


def geometry(nodes, root, vanilla):
    radius = radii(root, vanilla)
    rows = []
    for system, parent, children, moons in groups(nodes):
        for moon in moons:
            distance = orbit(moon)
            moon_radius = radius(moon)
            parent_radius = radius(parent)
            sibling_gap = min(
                (abs(distance - orbit(peer)) - moon_radius - radius(peer)
                 for peer in children if peer is not moon),
                default=float('inf'),
            )
            rows.append(Measurement(
                system.tokens[1], sprite_name(moon), distance, moon_radius / parent_radius,
                distance - parent_radius - moon_radius, sibling_gap,
            ))
    return rows


def comparable(nodes):
    editable = {
        id(field)
        for _, _, _, moons in groups(nodes)
        for moon in moons
        for field in moon.children_named('distance') + sprite(moon).children_named('scale')
    }

    def walk(node):
        return node.tokens, tuple(walk(child) for child in node.children if id(child) not in editable)

    return [(root.path, walk(root)) for root in nodes]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=DOCS.parent)
    parser.add_argument('--vanilla', type=Path, required=True)
    parser.add_argument('--base', type=Path)
    args = parser.parse_args()
    current = list(parse(args.repo, []))
    rows = geometry(current, args.repo, args.vanilla)
    for row in rows:
        assert row.proportion <= MAX_PROPORTION + 1e-6, ('proporción', row)
        assert min(row.parent_gap, row.sibling_gap) >= MIN_CLEARANCE - 1e-6, ('hueco de órbita', row)

    print(f'{len(rows)} lunas y cuerpos de ambientación en {len({row.system for row in rows})} sistemas.')
    print(f'Diámetro máximo al {100 * max(row.proportion for row in rows):.1f} % de su cuerpo padre.')
    print(f'Separación mínima con el padre {min(row.parent_gap for row in rows):.2f}.')
    print(f'Separación mínima entre satélites del mismo padre {min(row.sibling_gap for row in rows):.2f}.')

    if args.base:
        baseline = list(parse(args.base, []))
        assert comparable(baseline) == comparable(current), 'Cambios fuera de escala y órbita de las lunas.'
        previous = geometry(baseline, args.base, args.vanilla)
        changed = [new for old, new in zip(previous, rows) if old.distance != new.distance]
        reduced = sum(old.proportion > new.proportion for old, new in zip(previous, rows))
        print(f'Escalas reducidas {reduced}.')
        print(f'Radios orbitales ajustados {len(changed)} en {len({row.system for row in changed})} sistemas.')
        print('El resto de las definiciones de juego coincide con la base.')


if __name__ == '__main__':
    main()
