#!/usr/bin/env python3
"""Inventaria transferencias de naves y coteja los modelos con Endless Sky."""
import argparse
from collections import Counter, defaultdict
import csv
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "campaign_evolution"))
from auditar import parse

ACTION_LINE = re.compile(r'^\s*(?:"(?:give|take)"|(?:give|take))\s+(?:"ship"|ship)(?=\s)')
HEADER = (
    "archivo", "linea", "mision", "faccion", "rama", "disparador", "operacion",
    "modelo", "variante", "nombre_explicito", "nombre_efectivo", "id", "cantidad",
    "condiciones", "retirada_asociada", "licencias", "estado", "evidencia",
)
NATIVE_STATS = (
    "category", "required crew", "bunks", "fuel", "mass", "outfit space",
    "weapon capacity", "engine capacity", "speed", "accel",
    "energy generation", "max energy usage", "energy capacity", "fighter bays", "drone bays",
)


def walk(node, parents=()):
    yield node, parents
    for child in node.children:
        yield from walk(child, (*parents, node))


def format_nodes(nodes, depth=0):
    return " | ".join(
        ">" * level + " ".join(item.tokens)
        for node in nodes
        for item, level in flatten(node, depth)
    )


def flatten(node, level):
    yield node, level
    for child in node.children:
        yield from flatten(child, level + 1)


def branch_label(node, parents):
    for parent, container in reversed(list(zip(parents[1:], parents))):
        if parent.key != "action" or container.key != "conversation":
            continue
        siblings = container.children
        return next((n.tokens[1] for n in reversed(siblings[:siblings.index(parent)])
                     if n.key == "label"), "")
    return ""


def faction(root):
    if root.path.endswith("/test_start.txt"):
        return "Pruebas"
    match = re.search(r"\b(Colonial|Cylon)\b", root.tokens[1], re.I)
    return match.group(1).title() if match else "Compartida"


def child_value(node, key, fallback=""):
    return next((value.tokens[1] for value in node.children
                 if value.key == key and len(value.tokens) >= 2), fallback)


def base_model(nodes, model):
    return nodes[model].tokens[1] if model in nodes else model


def ship_licenses(nodes, model):
    node = nodes.get(model)
    if not node:
        return []
    local = [entry.tokens[0] for group in node.children_named("attributes")
             + node.children_named("add", "attributes")
             for licenses in group.children_named("licenses") for entry in licenses.children]
    if local:
        return local
    base = base_model(nodes, model)
    return ship_licenses(nodes, base) if base != model else []


def conditions(root, branch, action):
    relevant = list(root.children_named("source"))
    for condition in root.children_named("to"):
        if condition.tokens[1:] in (("offer",), ("accept",), ("complete",), ("fail",)):
            if condition.tokens[1] == "complete" and action != "complete":
                continue
            relevant.append(condition)
    if branch:
        for conversation in (node for node in root.walk() if node.key == "conversation"):
            for choice in conversation.children_named("choice"):
                for option in choice.children:
                    if option.children_named("goto", branch):
                        relevant.extend(option.children_named("to"))
    return format_nodes(relevant)


def inventory(repo, stats):
    roots = list(parse(repo, []))
    models = {root.tokens[-1]: root for root in roots if root.key == "ship"}
    native = {row["model"]: row for row in stats}
    transfers = []
    contextual = []
    seen = set()
    capture_callbacks = set()
    for root in roots:
        for node, parents in walk(root):
            tokens = node.tokens
            if tokens[:2] in {("give", "ship"), ("take", "ship")}:
                assert len(tokens) in {3, 4}, (node.path, node.line, tokens)
                trigger = next(parent.tokens[1] for parent in reversed(parents)
                               if parent.key == "on")
                branch = branch_label(node, parents)
                transfer_id = child_value(node, "id")
                count = int(child_value(node, "count", "1"))
                assert count > 0 and (not transfer_id or count == 1), (node.path, node.line)
                assert root.key == "mission", (node.path, node.line, root.tokens)
                assert tokens[2] in models, (node.path, node.line, tokens[2])
                if tokens[0] == "take":
                    assert transfer_id, (node.path, node.line)
                transfers.append((root, node, trigger, branch, transfer_id, count))
                seen.add((node.path, node.line))
            elif root.key == "start" and parents == (root,) and node.key == "ship":
                contextual.append((root, node, "inicio", "inicio"))
            elif root.key == "mission" and len(parents) == 2 and parents[-1].key == "npc" and node.key == "ship":
                npc = parents[-1]
                for event in npc.children_named("on", "capture"):
                    capture_callbacks.add((event.path, event.line))
                hints = {value for personality in npc.children_named("personality")
                         for value in personality.tokens[1:]}
                if "capture" in npc.tokens[1:] or ("board" in npc.tokens[1:] and "derelict" in hints):
                    note = "objetivo capture" if "capture" in npc.tokens[1:] else "board de NPC derelict"
                    contextual.append((root, node, "npc", note))

    found = {(file.relative_to(repo).as_posix(), line)
             for file in (repo / "data").rglob("*.txt")
             for line, text in enumerate(file.read_text(encoding="utf-8-sig").splitlines(), 1)
             if ACTION_LINE.match(text)}
    assert seen == found, (seen - found, found - seen)
    links = defaultdict(list)
    for _, node, trigger, _, transfer_id, _ in transfers:
        if transfer_id:
            links[transfer_id, node.tokens[2], node.key].append(f"{node.path}:{node.line} ({trigger})")

    rows = []
    for root, node, trigger, branch, transfer_id, count in transfers:
        op, _, model, *given = node.tokens
        other = links[transfer_id, model, "give" if op == "take" else "take"]
        stats_row = native.get(model)
        assert stats_row, (node.path, node.line, model, "modelo ausente de la exportación nativa")
        base = base_model(models, model)
        explicit = given[0] if given else ""
        effective = (explicit or "frase civilian (nombre generado)") if op == "give" else "nombre que tenga el casco identificado"
        grant = sorted({n.tokens[1] for action in root.children_named("on")
                        for n in action.walk() if len(n.tokens) > 1 and n.key == "set"
                        and n.tokens[1].startswith("license:")})
        flags = [part.tokens[0] for part in node.children if part.tokens[0] != "id"]
        proof = " | ".join([*flags, *(f"{key}={stats_row[key]}" for key in NATIVE_STATS)])
        rows.append((
            node.path, node.line, root.tokens[1], faction(root), branch, trigger, op,
            base, model if model != base else "", explicit, effective, transfer_id, count,
            conditions(root, branch, trigger), " | ".join(other),
            "modelo: " + ", ".join(ship_licenses(models, model)) + " | misión: " + ", ".join(grant),
            ("Pruebas" if faction(root) == "Pruebas" else "Retirada histórica sin entrega actual"
             if op == "take" and not other else "Cotejo estático y catálogo nativo"),
            proof,
        ))
    for root, node, trigger, note in contextual:
        model = node.tokens[1]
        base = base_model(models, model)
        name = node.tokens[2] if len(node.tokens) > 2 else ""
        assert model in models or model in native, (node.path, node.line, model)
        rows.append((
            node.path, node.line, root.tokens[1], faction(root), "", trigger, trigger,
            base, model if model != base else "", name,
            name or "resuelto por el motor", "", 1, conditions(root, "", trigger), "",
            ", ".join(ship_licenses(models, model)),
            "Sin transferencia directa" if trigger == "npc" else "Nave inicial",
            note,
        ))
    totals = Counter(row[6] for row in rows)
    print(f"{len([r for r in roots if r.key == 'mission'])} misiones; {dict(totals)}; "
          f"{len(capture_callbacks)} callbacks NPC de captura, que no transfieren cascos por sí solos.")
    return sorted(rows, key=lambda row: (row[0], row[1]))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[2])
    cli.add_argument("--ships", required=True, type=Path, help="Exportación --ships --loaded --variants")
    cli.add_argument("--out", required=True, type=Path)
    args = cli.parse_args()
    with args.ships.open(encoding="utf-8", newline="") as stream:
        rows = inventory(args.repo, list(csv.DictReader(stream)))
    with args.out.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(HEADER)
        writer.writerows(rows)


if __name__ == "__main__":
    main()
