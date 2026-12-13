#!/usr/bin/env python3
"""Verifica que el lote solo altera nombres de entrega y la guarda de devolución."""
import argparse
from collections import Counter
from pathlib import Path
import re

from inventariar import parse


def guards(repo, baseline):
    roots = list(parse(repo, []))
    changes = {}
    names = []
    for root in roots:
        if root.key != "mission":
            continue
        match = re.fullmatch(r"BSG32 (Colonial|Cylon) Trial (\d+) Return", root.tokens[1])
        if match:
            side, number = match.groups()
            exact = ("total ships", ">", f"ship model: BSG32 Trial {side} {number}")
            old = ("total ships", ">=", "2")
            tests = [test for offer in root.children_named("to", "offer") for test in offer.children]
            if baseline:
                candidates = [test for test in tests if test.tokens == old and not test.children]
            else:
                candidates = [test for test in tests if test.tokens == ("or",)
                              and [child.tokens for child in test.children] == [old, exact]
                              and not any(child.children for child in test.children)]
            assert len(candidates) == 1, root.tokens
            changes[root.path, candidates[0].line] = ("guard", exact)
        for node in root.walk():
            if node.tokens[:2] != ("give", "ship") or node.path.endswith("/test_start.txt"):
                continue
            name = node.tokens[3] if len(node.tokens) == 4 else ""
            if not baseline:
                assert name, (node.path, node.line)
            names.append(name)
            changes[node.path, node.line] = ("give", node.tokens[:3])
    assert sum(kind == "guard" for kind, _ in changes.values()) == 24
    return changes, names


def tree(repo, changes):
    def normalized(node):
        kind, tokens = changes.get((node.path, node.line), ("", node.tokens))
        children = () if kind == "guard" else tuple(normalized(child) for child in node.children)
        return node.path, tokens, children

    return [normalized(root) for root in list(parse(repo, []))]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--base", required=True, type=Path)
    cli.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[2])
    args = cli.parse_args()
    old, old_names = guards(args.base, baseline=True)
    new, new_names = guards(args.repo, baseline=False)
    assert tree(args.base, old) == tree(args.repo, new)
    changes = [new_name for old_name, new_name in zip(old_names, new_names, strict=True)
               if old_name != new_name]
    assert len(changes) == 68 and len(set(changes)) == 68
    assert Counter(old_names)[""] == 44
    print("68 nombres visibles y 24 guardas comprobados; el resto del árbol de juego coincide.")


if __name__ == "__main__":
    main()
