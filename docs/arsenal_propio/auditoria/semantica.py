"""Compara el árbol de datos sin depender del productor de recursos de la PR."""
from argparse import ArgumentParser
from collections import Counter
from dataclasses import dataclass, field
import csv
from pathlib import Path
import re

TOKEN = re.compile(r'"([^"]*)"|`([^`]*)`|([^\s#]+)|(#.*)')


@dataclass
class Node:
    tokens: tuple
    site: str
    children: list = field(default_factory=list)

    def value(self):
        return self.tokens, tuple(c.value() for c in self.children)


def parse(path, scope):
    root = Node((), '')
    stack = [(-1, root)]
    for number, line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(), 1):
        body = line.lstrip(' \t')
        fields = []
        for t in TOKEN.finditer(body):
            if t[4]:
                break
            fields.append(next(v for v in t.groups() if v is not None))
        if not fields:
            continue
        indent = len(line)-len(body)
        while stack[-1][0] >= indent:
            stack.pop()
        node = Node(tuple(fields), f'{path.relative_to(scope)}:{number}')
        stack[-1][1].children.append(node)
        stack.append((indent, node))
    return root.children


def documents(repo):
    return {path.relative_to(repo): parse(path, repo)
            for path in sorted((repo/'data').rglob('*.txt'))}


def effects(*states):
    return {node.tokens[1]: node for state in states for nodes in state.values()
            for node in nodes if node.tokens[0] == 'effect' and len(node.tokens) > 1}


def check(test, message):
    if not test:
        raise ValueError(message)


def compare(old_docs, new_docs, vanilla):
    old_effects = effects(vanilla, old_docs)
    new_effects = effects(vanilla, new_docs)
    created, consumers = set(), set()
    rows = []
    local_ids = {}
    counts = Counter()

    def walk(left, right, kind, owner, path=()):
        a, b = left.tokens, right.tokens
        key = a[0]
        check(key == b[0], f'Claves distintas {left.site} / {right.site}')
        if a != b:
            parent = path[-1] if path else ''
            visual = ((kind == 'outfit' and len(path) == 1 and key == 'thumbnail')
                      or (kind == 'outfit' and 'weapon' in path and key in {'sprite','hardpoint sprite','icon'})
                      or (kind == 'effect' and len(path) == 1 and key == 'sprite'))
            if visual:
                check(a[2:] == b[2:] and len(a) == len(b) and len(a) >= 2,
                      f'Opciones de sprite distintas en {right.site}')
                counts['rutas visuales'] += 1
            elif kind == 'outfit' and parent == 'weapon' and key.endswith(' effect'):
                check(a[2:] == b[2:] and len(a) == len(b), f'Cantidad de efectos distinta: {right.site}')
                old = old_effects.get(a[1])
                new = new_effects.get(b[1])
                check(old and new, f'Efecto sin definición: {right.site}')
                check(len(old.children) == len(new.children), f'Atributos de efectos distintos: {right.site}')
                for origin, alias in zip(old.children, new.children):
                    walk(origin, alias, 'effect', b[1], ('effect',))
                consumers.add(b[1])
                counts['alias equivalentes'] += 1
            else:
                raise ValueError(f'Cambio de {owner}: {left.site} {a} → {right.site} {b}')
            rows.append((owner, key, ' / '.join(a[1:]), ' / '.join(b[1:]), left.site, right.site))
        check(len(left.children) == len(right.children), f'Número de atributos distinto: {right.site}')
        for origin, updated in zip(left.children, right.children):
            walk(origin, updated, kind, owner, (*path, key))

    check(old_docs.keys() <= new_docs.keys(), 'Faltan archivos de datos')
    for path, nodes in old_docs.items():
        other = new_docs[path]
        check(len(nodes) == len(other), f'Número de definiciones distinto en {path}')
        for a, b in zip(nodes, other):
            check(a.tokens == b.tokens, f'Cabecera distinta en {b.site}')
            kind = a.tokens[0]
            owner = a.tokens[1] if len(a.tokens) > 1 else kind
            counts[f'nodos {kind}'] += 1
            if kind == 'outfit':
                local_ids[owner] = b.site
            if a.value() != b.value():
                walk(a,b,kind,owner)
    for path in new_docs.keys()-old_docs.keys():
        for extra in new_docs[path]:
            check(extra.tokens[0] == 'effect' and len(extra.tokens) == 2,
                  f'Definición añadida fuera de los efectos: {extra.site}')
            check(extra.tokens[1] not in old_effects and extra.tokens[1] not in created,
                  f'Colisión de nombre de efecto: {extra.site}')
            created.add(extra.tokens[1])
    check(created == consumers, f'Efectos nuevos y alias no coinciden: {created ^ consumers}')
    counts['efectos nuevos'] = len(created)
    counts['IDs locales únicos'] = len(local_ids)
    return rows, counts


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('base', type=Path)
    p.add_argument('candidata', type=Path)
    p.add_argument('juego', type=Path)
    p.add_argument('csv', type=Path)
    args = p.parse_args()
    rows, counts = compare(documents(args.base), documents(args.candidata), documents(args.juego))
    with args.csv.open('w', encoding='utf-8', newline='') as output:
        writer = csv.writer(output, lineterminator='\n')
        writer.writerow(('id', 'campo visual', 'base', 'candidata', 'origen', 'destino'))
        writer.writerows(sorted(set(rows)))
    for key in sorted(counts):
        print(f'{key},{counts[key]}')
    print('SEMANTICA_OK')


if __name__ == '__main__':
    main()
