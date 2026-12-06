#!/usr/bin/env python3
"""Inventaría y comprueba los datos de Undertow y la expansión Zha'kor."""
import argparse
from collections import Counter, defaultdict
import re
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "campaign_evolution"))
from auditar import conditions, hops, parse, write_csv  # noqa: E402

KEYWORDS = re.compile(r"undertow|zha['’ ]?kor|\bJano\b|\bJanus\b|Iason Rell|Oraculo-12|Palimpsest|anomal[ií]|civilizaci[oó]n antigua|vestigio", re.I)
KINDS = ("mission", "fleet", "ship", "government", "event", "system", "planet", "news", "outfit", "wormhole")
LEGACY = ("data/the_undertow.txt", "data/undertow_prelude.txt")
WORLDS = {"Coldwell", "Needle Crossing", "Mercy Reach", "Palimpsest Vault", "BSG ZK Second Sky"}


def inventory(roots, path):
    rows = []
    total = 0
    for root in roots:
        occurrences = []
        terms = set()
        for node in root.walk():
            matches = {match.group().casefold() for token in node.tokens for match in KEYWORDS.finditer(token)}
            if matches:
                occurrences.append(str(node.line))
                terms.update(matches)
        if occurrences:
            total += len(occurrences)
            rows.append((root.key, root.tokens[-1], root.path, root.line, " | ".join(sorted(terms)), " ".join(occurrences)))
    write_csv(path, ("tipo", "definicion", "archivo", "linea_definicion", "conceptos", "lineas_de_referencia"), rows)
    return total


def extract(nodes, kind):
    return [node for node in nodes if node.key == kind and len(node.tokens) > 1]


def direct_values(root, key):
    return [" ".join(child.tokens[1:]) for child in root.children_named(key) if len(child.tokens) > 1]


def shape(nodes):
    graph = defaultdict(set)
    placement = {}
    for node in extract(nodes, "system"):
        system = node.tokens[1]
        for link in direct_values(node, "link"):
            graph[system].add(link)
            graph[link].add(system)
        for obj in node.walk():
            if obj.key == "object" and len(obj.tokens) > 1:
                placement[obj.tokens[1]] = system
    return graph, placement


def num(rows, kind):
    return len({node.tokens[1] for node in extract(rows, kind)})


def validate(data, vanilla, fresh, issues):
    indexes = {kind: {node.tokens[1] for node in extract(data + vanilla, kind)} for kind in KINDS}

    def ref(kind, target, owner):
        if target not in indexes[kind]:
            issues.append(f"{owner.path}:{owner.line} · {kind} ausente {target}")

    flags = {"BSG ZK Local Breach": "bsg zhakor breach confirmed",
             "BSG ZK Corridor Attack": "bsg undertow invasion active",
             "BSG ZK Corridor Relief": "bsg zhakor relief corridor",
             "BSG ZK Controlled Aperture": "bsg zhakor aperture open",
             "BSG ZK Expedition Contained": "bsg zhakor rebuilding"}
    for root in fresh:
        for node in root.walk():
            if len(node.tokens) < 2:
                continue
            key, target, *_ = node.tokens
            if node is not root and key in {"event", "government", "waypoint", "stopover", "ship", "wormhole"}:
                ref({"waypoint": "system", "stopover": "planet"}.get(key, key), target, node)
            if key in {"source", "destination", "planet"} and root.key in {"mission", "news"}:
                for name in node.tokens[1:]:
                    ref("planet", name, node)
            if key in {"has", "not"} and target.startswith("event: "):
                ref("event", target.removeprefix("event: "), node)
            if key in {"has", "not"} and re.search(r": (?:active|done|offered|failed)$", target):
                ref("mission", target.rsplit(": ", 1)[0], node)
        for node in root.children_named("set"):
            if root.tokens[1] in flags and node.tokens[1] == flags[root.tokens[1]]:
                del flags[root.tokens[1]]
    if flags:
        issues.append(f"Faltan transiciones {flags}")

    missions = {root.tokens[1]: root for root in extract(data, "mission")}
    for side in ("Colonial", "Cylon"):
        front = missions[f"BSG {side} Front 1"]
        if not any(node.tokens == ("has", f"BSG {side} Undertow Prelude 3: done") for node in front.walk()):
            issues.append(f"{side} perdió su requisito de preludio para el frente.")
        for number in (1, 2):
            prelude = missions[f"BSG {side} Undertow Prelude {number}"]
            for node in prelude.walk():
                if node.tokens in {
                    ("has", "bsg undertow finale released"),
                    ("has", "bsg zhakor breach confirmed"),
                    ("has", "bsg undertow invasion active"),
                    ("has", "bsg janus collapsed"),
                }:
                    issues.append(f"{side} Preludio {number} depende de un hito tardío: {node.tokens[1]}")
                if node.tokens == ("government", "BSG The Undertow"):
                    issues.append(f"{side} Preludio {number} identifica el contacto antes de XXII.")

    graph, placement = shape(data)
    for origin, destination in (("Coldwell Exchange", "Port Mercy"), ("Vigil Listening Post", "Silent Meridian Anchorage"),
                                ("Nexus Logistics Ring", "Port Mercy"), ("Needle Anchorage", "Coldwell Exchange")):
        start, end = placement.get(origin), placement.get(destination)
        if not start or not end or hops(graph, start, end) is None:
            issues.append(f"Ruta civil sin conexión {origin} → {destination}")
    wormhole = next(node for node in fresh if node.key == "wormhole")
    links = {child.tokens[1:] for child in wormhole.children_named("link")}
    if links != {("Palimpsest Vault", "BSG ZK Second Sky"), ("BSG ZK Second Sky", "Palimpsest Vault")}:
        issues.append("El umbral necesita pasos recíprocos.")
    second_sky = next(node for node in fresh if node.tokens == ("system", "BSG ZK Second Sky"))
    if not second_sky.children_named("inaccessible") or graph["BSG ZK Second Sky"]:
        issues.append("El segundo cielo es accesible fuera de fase.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[2])
    cli.add_argument("--base", type=Path, required=True)
    cli.add_argument("--vanilla", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    before = list(parse(args.base, []))
    after = list(parse(args.repo, []))
    vanilla = list(parse(args.vanilla, []))
    fresh = [root for root in after if root.path.startswith("data/zhakor_")]
    legacy_missions = [root for root in extract(after, "mission") if root.path in LEGACY]
    related_missions = legacy_missions + extract(fresh, "mission")
    issues = []
    validate(after, vanilla, fresh, issues)
    for path in (args.repo / "data").glob("zhakor_*.txt"):
        if not path.read_bytes().isascii() or re.search(r"\b(?:TODO|FIXME|debug|placeholder)\b", path.read_text(), re.I):
            issues.append(f"Texto o caracteres no permitidos en {path.name}")

    ref_count = inventory(before, out / "inventario_undertow.csv")
    write_csv(out / "misiones.csv",
              ("id", "nombre_visible", "archivo", "origen", "destino", "paso", "escalas", "objetivos_npc", "recompensa"),
              [(root.tokens[1], " | ".join(direct_values(root, "name")), root.path,
                *(" | ".join(direct_values(root, key)) for key in ("source", "destination", "waypoint", "stopover", "npc")),
                " | ".join(" ".join(node.tokens[1:]) for node in root.walk() if node.key == "payment"))
               for root in related_missions])
    write_csv(out / "dependencias.csv", ("mision", "ambito", "tipo", "condicion", "alternativa"),
              [(root.tokens[1], condition.tokens[1], node.key, " ".join(node.tokens[1:]), optional)
               for root in related_missions for condition in root.children_named("to")
               if len(condition.tokens) > 1 for node, optional in conditions(condition)])
    fleet_roots = [n for n in extract(after, "fleet") if n in fresh or n.tokens[1] in
                   {"BSG Undertow Incursion", "BSG Coldwell Evidence Watch", "BSG Joint Defense Patrol"}]
    write_csv(out / "flotas.csv", ("flota", "gobierno", "peso", "composicion"),
              [(root.tokens[1], " | ".join(direct_values(root, "government")), variant.tokens[-1],
                " + ".join(" ".join(ship.tokens) for ship in variant.children))
               for root in fleet_roots for variant in root.children_named("variant")])
    write_csv(out / "sistemas.csv", ("sistema", "cambio", "enlace_o_acceso"),
              [("Coldwell", "Sondeo, cierre y recuperacion de Coldwell Ore Siding", "Coldwell Exchange operativo"),
               ("Needle Crossing", "Bloqueo, retiro, precio sanitario y taller cerrado", "Needle Anchorage operativo"),
               ("Mercy Reach", "Trafico de socorro, traslado y registro", "Acceso por Coldwell, Needle o Blackglass"),
               ("Palimpsest Vault", "Entrada al umbral tras calibrar el entramado", "Palimpsest Approach conserva su enlace"),
               ("BSG ZK Second Sky", "Sondeo y cierre del acceso", "Portal reciproco hasta el cierre; salida de emergencia y baliza con combustible")])
    write_csv(out / "eventos.csv", ("id", "estados", "cambios"),
              [(root.tokens[1], " | ".join(" ".join(node.tokens) for node in root.children if node.key in {"set", "clear"}),
                " | ".join(" ".join(node.tokens) for node in root.children if node.key in {"system", "planet", "wormhole"}))
               for root in extract(fresh, "event")])
    metrics = [(kind, num(before, kind), num(after, kind)) for kind in KINDS]
    metrics += [("variantes navales declaradas", sum(len(n.tokens) == 3 for n in extract(before, "ship")),
                 sum(len(n.tokens) == 3 for n in extract(after, "ship"))),
                ("misiones narrativas nuevas", 0, sum(not n.children_named("invisible") for n in extract(fresh, "mission"))),
                ("sistemas con cambios de fase nuevos", 0, len(WORLDS))]
    write_csv(out / "comparacion_antes_despues.csv", ("indicador", "antes", "despues"), metrics)
    hull_roots = [r for r in extract(after, "ship") if r.tokens[1].startswith("Undertow ")]
    write_csv(out / "naves.csv", ("modelo", "archivo", "sprite", "miniatura", "armas_y_outfits_declarados", "hangar"),
              [(root.tokens[1], root.path, " | ".join(direct_values(root, "sprite")), " | ".join(direct_values(root, "thumbnail")),
                " | ".join(" ".join(o.tokens) for n in root.children_named("outfits") for o in n.children),
                " | ".join(direct_values(root, "bay")))
               for root in hull_roots if root.children_named("sprite")])
    for issue in issues:
        print(issue, file=sys.stderr)
    print(f"Referencias de base: {ref_count}. Cambios nuevos: {dict(Counter(node.key for node in fresh))}.")
    print(f"Errores de la expansión: {len(issues)}.")
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
