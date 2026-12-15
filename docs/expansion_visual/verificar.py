#!/usr/bin/env python3
"""Comprueba el alcance visual, los recursos y la igualdad de los datos jugables."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

from PIL import Image

DOCS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DOCS / 'living_ports'))
from auditar_puertos import ASSET_EXTENSIONS, variants
from auditar import parse


def visual_field(node, parent):
    return ((node.key == 'scene' and parent == 'conversation' and len(node.tokens) == 2)
            or (node.key == 'landscape' and parent == 'planet' and len(node.tokens) >= 2)
            or (node.key == 'portrait' and parent == 'news' and len(node.tokens) >= 2))


def gameplay(node, parent=None):
    if visual_field(node, parent):
        return None
    return (node.tokens, tuple(result for child in node.children
                               if (result := gameplay(child, node.key)) is not None))


def image_files(root):
    return {path.relative_to(root).as_posix(): path for path in (root / 'images').rglob('*')
            if path.is_file() and path.suffix.lower() in ASSET_EXTENSIONS}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def references(nodes):
    def visit(node, parent):
        if visual_field(node, parent) or (node.key in {'sprite', 'thumbnail'} and len(node.tokens) == 2):
            for sprite in node.tokens[1:]:
                yield node.key, sprite
        for child in node.children:
            yield from visit(child, node.key)
    return Counter(reference for node in nodes for reference in visit(node, None))


def coverage(nodes):
    missions = [node for node in nodes if node.key == 'mission']
    conversations = [sub for mission in missions for sub in mission.walk() if sub.key == 'conversation']
    news = [node for node in nodes if node.key == 'news']
    return {
        'misiones': len(missions),
        'misiones_con_escena': sum(any(con.children_named('scene') for con in mission.walk()
                                      if con.key == 'conversation') for mission in missions),
        'conversaciones_de_mision': len(conversations),
        'conversaciones_de_mision_con_escena': sum(bool(node.children_named('scene')) for node in conversations),
        'noticias': len(news),
        'noticias_con_retrato': sum(bool(node.children_named('portrait')) for node in news),
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--base', type=Path, required=True)
    cli.add_argument('--repo', type=Path, default=DOCS.parent)
    cli.add_argument('--vanilla', type=Path, required=True)
    cli.add_argument('--inventario', type=Path,
                     help='Carpeta con los inventarios de la entrega que se compara')
    args = cli.parse_args()

    old_nodes, new_nodes = [list(parse(tree, [])) for tree in (args.base, args.repo)]
    assert [(node.path, gameplay(node)) for node in old_nodes] == [
        (node.path, gameplay(node)) for node in new_nodes], 'Diferencias fuera de campos visuales'

    old_files, new_files = [image_files(tree) for tree in (args.base, args.repo)]
    old_hashes = {name: digest(path) for name, path in old_files.items()}
    new_hashes = {name: digest(path) for name, path in new_files.items()}
    assert all(new_hashes.get(name) == expected for name, expected in old_hashes.items()), 'Cambio en archivos preexistentes'
    added = new_files.keys() - old_files.keys()

    report = args.inventario or args.repo / 'docs/expansion_visual'
    catalog = variants((args.repo,))
    old_catalog = variants((args.base,))
    vanilla_catalog = variants((args.vanilla,))
    changed_refs = references(new_nodes) - references(old_nodes)
    additions = {sprite for kind, sprite in changed_refs}
    assert additions <= catalog.keys() | vanilla_catalog.keys(), 'Referencia nueva no resuelta'
    with (report / 'referencias.csv').open(encoding='utf-8', newline='') as stream:
        listed = list(csv.DictReader(stream))
    assert {row['sprite'] for row in listed} == additions, 'Inventario de referencias incompleto'
    added_names = catalog.keys() - old_catalog.keys()
    assert added_names <= additions, 'Arte nuevo sin referencia'
    assert {name.casefold() for name in added_names}.isdisjoint(
        name.casefold() for name in (old_catalog.keys() | vanilla_catalog.keys())), 'Colisión de sprite'
    assert len({name.casefold() for name in added_names}) == len(added_names), 'Colisión entre altas'
    copies_by_hash = Counter(new_hashes.values())
    assert all(copies_by_hash[new_hashes[name]] == 1 for name in added), 'Alta binaria duplicada'

    with (report / 'imagenes.csv').open(encoding='utf-8', newline='') as stream:
        images = {row['archivo']: row for row in csv.DictReader(stream)}
    assert set(images) == added, 'Inventario de archivos incompleto'
    for name, row in images.items():
        with Image.open(new_files[name]) as image:
            image.verify()
        with Image.open(new_files[name]) as image:
            image.load()
            assert image.size == (int(row['ancho']), int(row['alto'])), name
            assert new_files[name].stat().st_size == int(row['bytes']), name
            if row['superficie'] == 'portrait':
                side = 240 if '@2x' in name else 120
                assert image.size == (side, side) and image.mode == 'RGBA', name
                assert image.getchannel('A').getextrema() == (0, 255), name
                assert image.getpixel((0, 0))[3] == 0, name
            else:
                size = (540, 320) if row['superficie'] == 'scene' else (720, 360)
                assert image.size == size and image.mode == 'RGB', name
    for name in added_names:
        scales = sorted(scale for scale, _ in catalog[name])
        assert scales == ([1, 2] if name.startswith('portrait/') else [1]), name

    print(json.dumps({
        'antes': coverage(old_nodes) | {
            'archivos_de_imagen': len(old_files),
            'bytes_de_imagen': sum(path.stat().st_size for path in old_files.values()),
            'grupos_hash_duplicado': sum(count > 1 for count in Counter(old_hashes.values()).values()),
            'sprites_sin_referencia_textual_directa': len(old_catalog.keys() - {
                sprite for _, sprite in references(old_nodes)}),
        },
        'despues': coverage(new_nodes) | {
            'archivos_de_imagen': len(new_files),
            'bytes_de_imagen': sum(path.stat().st_size for path in new_files.values()),
        },
        'nuevos': {
            'archivos': len(added), 'sprites': len(added_names),
            'bytes': sum(new_files[name].stat().st_size for name in added),
            'sprites_reutilizados': sorted(additions - added_names),
            'referencias': len(listed),
        },
        'cambios_no_visuales': 0,
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
