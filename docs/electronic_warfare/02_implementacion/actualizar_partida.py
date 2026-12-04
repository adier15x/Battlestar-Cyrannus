#!/usr/bin/env python3
"""Crea una copia de una partida anterior con las capacidades de casco de EW02."""
import argparse
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '01_auditoria/herramientas'))
from auditar import files, parse

CAPACITY = 'bsg computer capacity'


def is_ew(key):
    return key == CAPACITY or key.startswith('bsg ew ')


def capacities(repo):
    result = {}
    for ship in files(repo, True):
        if len(ship.t) != 2 or ship.t[0] != 'ship':
            continue
        for attrs in ship.children:
            if attrs.t == ['attributes']:
                values = {c.t[0]: c.t[1] for c in attrs.children if len(c.t) == 2 and is_ew(c.t[0])}
                if values:
                    result.setdefault(ship.t[1], {}).update(values)
    return result


def migrate(repo, input_path, output_path):
    source = input_path.read_bytes()
    lines = source.decode('utf-8-sig').splitlines(keepends=True)
    base = capacities(repo)
    inserts = {}
    for ship in parse(input_path, input_path.parent, False):
        if len(ship.t) != 2 or ship.t[0] != 'ship' or ship.t[1] not in base:
            continue
        attrs = next((n for n in ship.children if n.t == ['attributes']), None)
        if not attrs or any(is_ew(n.t[0]) for n in attrs.children):
            continue
        # Edit only the saved ship's base attributes block. Mission NPCs and
        # UUIDs are serialized elsewhere and remain byte-for-byte unchanged.
        index = int(attrs.site.rsplit(':',1)[1])
        current = lines[index-1]
        parent_indent = re.match(r'[ \t]*',current)[0]
        if attrs.children:
            index = int(attrs.children[0].site.rsplit(':',1)[1])-1
            indent = re.match(r'[ \t]*',lines[index])[0]
        else:
            indent = parent_indent + '\t'
        newline = '\r\n' if current.endswith('\r\n') else '\n'
        inserts[index] = [f'{indent}"{key}" "{value}"{newline}' for key,value in base[ship.t[1]].items()]
    for index in sorted(inserts,reverse=True):
        lines[index:index] = inserts[index]
    output = ''.join(lines).encode('utf-8')
    if source.startswith(b'\xef\xbb\xbf'):
        output = b'\xef\xbb\xbf'+output
    with output_path.open('xb') as stream:
        stream.write(output)
    return len(inserts)


if __name__ == '__main__':
    main = argparse.ArgumentParser(description=__doc__)
    for name in ('repo','entrada','salida_nueva'):
        main.add_argument(name,type=Path)
    args = main.parse_args()
    print(f'{migrate(args.repo.resolve(),args.entrada.resolve(),args.salida_nueva)} cascos actualizados en la copia.')
