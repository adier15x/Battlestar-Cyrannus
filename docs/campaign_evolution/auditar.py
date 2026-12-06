#!/usr/bin/env python3
"""Inventario y comprobaciones estáticas para los datos de Cyrannus."""
import argparse
import csv
import json
import re
from collections import Counter, defaultdict, deque
from dataclasses import dataclass, field
from pathlib import Path
from statistics import median

TOKEN = re.compile(r'"([^"]*)"|`([^`]+)`|([^\s"`]+)')
STATE = re.compile(r"^(.+): (done|active|offered|failed)$")
DEVELOPER = re.compile(r"\b(?:TODO|FIXME|WIP)\b|(?i:\b(?:placeholder|sandbox|debug|lorem)\b|nivel\(es\))")
GOALS = {"kill", "destroy", "board", "capture", "assist", "save", "escort", "evade",
         "scan cargo", "scan outfits", "accompany", "disable", "provoke"}
VISIBLE = {"name", "description", "dialog", "log", "text", "about", "message"}
CONTAINERS = {"label", "action", "choice", "branch", "scene", "goto", "accept", "decline",
              "defer", "launch", "flee", "die", "depart", "explode", "to", "name"}


@dataclass
class Node:
    path: str
    line: int
    tokens: tuple
    children: list = field(default_factory=list)

    @property
    def key(self):
        return self.tokens[0]

    def walk(self):
        yield self
        for child in self.children:
            yield from child.walk()

    def children_named(self, *tokens):
        return [node for node in self.children if node.tokens[:len(tokens)] == tokens]


def parse(root, issues):
    files = sorted((root / "data").rglob("*.txt"))
    if (root / "plugin.txt").is_file():
        files.append(root / "plugin.txt")
    for path in files:
        stack = []
        for line_no, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
            stripped = line.lstrip()
            if not stripped or stripped.startswith("#"):
                continue
            indent = len(line) - len(stripped)
            matches = list(TOKEN.finditer(stripped))
            tokens = tuple(next(part for part in match.groups() if part is not None) for match in matches)
            if stripped.count('"') % 2 and "`" not in stripped or stripped.count("`") % 2:
                issues.append(("revision", "delimitador", str(path.relative_to(root)), line_no, "", stripped[:100]))
            if not tokens:
                continue
            node = Node(str(path.relative_to(root)), line_no, tokens)
            while stack and stack[-1][0] >= indent:
                stack.pop()
            if stack:
                stack[-1][1].children.append(node)
            else:
                yield node
            stack.append((indent, node))


def conditions(node, optional=False):
    for child in node.children:
        if child.key in {"and", "or"}:
            yield from conditions(child, optional or child.key == "or")
        else:
            yield child, optional


def hops(graph, source, target):
    queue = deque([(source, 0)])
    visited = {source}
    while queue:
        here, count = queue.popleft()
        if here == target:
            return count
        for neighbor in graph[here] - visited:
            visited.add(neighbor)
            queue.append((neighbor, count + 1))
    return None


def write_csv(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--repo", type=Path, default=Path.cwd())
    cli.add_argument("--vanilla", type=Path, help="Raíz de Endless Sky 0.11.4 con data e images")
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--strict", action="store_true", help="Devuelve 1 si se detectan errores estructurales")
    args = cli.parse_args()
    issues = []
    local = list(parse(args.repo, issues))
    vanilla = list(parse(args.vanilla, [])) if args.vanilla else []
    roots = vanilla + local
    indexes = defaultdict(set)
    missions = {}
    graph = defaultdict(set)
    planet_systems = defaultdict(set)
    sprites = set()
    license_grants = set()
    for root in (args.vanilla, args.repo):
        if not root:
            continue
        for path in (root / "images").rglob("*"):
            if path.suffix.lower() in {".png", ".jpeg", ".jpg", ".webp"}:
                name = path.relative_to(root / "images").with_suffix("").as_posix()
                name = re.sub(r"(?:@[12]x|@sw|[+~^=\-]\d*)+$", "", name)
                sprites.add(name)

    def issue(level, code, node, owner, details):
        issues.append((level, code, node.path, node.line, owner, details))

    for x in roots:
        if len(x.tokens) < 2:
            continue
        kind, name, *_ = x.tokens
        indexes[kind].add(name)
        if kind == "ship" and len(x.tokens) == 3:
            indexes[kind].add(x.tokens[2])
        if kind == "system":
            for y in x.children:
                t = y.tokens
                if t[0] == "link" or t[:2] == ("add", "link"):
                    for dest in t[1 if t[0] == "link" else 2:]:
                        graph[name].add(dest)
                        graph[dest].add(name)
                if t[:2] == ("remove", "link"):
                    for dest in t[2:]:
                        graph[name].discard(dest)
                        graph[dest].discard(name)
            for y in x.walk():
                if y.key == "object" and len(y.tokens) > 1:
                    planet_systems[y.tokens[1]].add(name)
    for x in local:
        for y in x.walk():
            if y.key == "set" and len(y.tokens) > 1 and y.tokens[1].startswith("license: "):
                license_grants.add(y.tokens[1][9:])
        if x.key != "mission" or len(x.tokens) < 2:
            continue
        name = x.tokens[1]
        if name in missions:
            issue("error", "id-duplicado", x, name, f"Primera definición: {missions[name].path}:{missions[name].line}")
        missions[name] = x

    inventory, dependencies = [], []
    mandatory = defaultdict(set)
    patterns = defaultdict(list)
    objectives = Counter()
    rewards = defaultdict(list)
    for x in local:
        owner = x.tokens[1] if len(x.tokens) > 1 else x.key
        if x.key in {"ship", "outfit"}:
            for y in x.walk():
                if y.key == "licenses":
                    for z in y.children:
                        value = z.key
                        if value.startswith("BSG ") and value not in license_grants and value + " License" not in indexes["outfit"]:
                            issue("revision", "licencia-sin-origen", z, owner, value)
        for y in x.walk():
            t = y.tokens
            if len(t) > 1 and y.key == "event" and y is not x and t[1] not in indexes["event"]:
                issue("error" if args.vanilla else "revision", "evento-inexistente", y, owner, t[1])
            if args.vanilla and len(t) > 1 and y.key in {"sprite", "thumbnail", "scene", "portrait", "landscape"} and t[1] not in sprites:
                issue("revision", "imagen-sin-resolver", y, owner, t[1])
        if x.key != "mission":
            continue
        phase = x.path.removeprefix("data/").removesuffix(".txt")
        faction = "Colonial" if "colonial" in owner.lower() else "Cylon" if "cylon" in owner.lower() else "Común"
        location = next((a.key for a in x.children if a.key in {"job", "job board", "landing", "boarding", "entering", "assisting", "shipyard", "outfitter"}), "spaceport")
        flags = {a.key for a in x.children}
        source = next((a.tokens[1] for a in x.children_named("source") if len(a.tokens) == 2), "")
        dest = next((a.tokens[1] for a in x.children_named("destination") if len(a.tokens) == 2), "")
        waypoints = [a.tokens[1] for a in x.children_named("waypoint") if len(a.tokens) == 2]
        goals = {value for a in x.children_named("npc") for value in a.tokens[1:] if value in GOALS}
        goals |= flags & {"cargo", "passengers", "waypoint", "stopover"}
        objectives.update(goals)
        payment = [a.tokens[1] for b in x.children_named("on", "complete") for a in b.children_named("payment") if len(a.tokens) > 1]
        names = x.children_named("name")
        visible = names[0].tokens[1] if names and len(names[0].tokens) > 1 else owner
        inventory.append((owner, visible, x.path, x.line, phase, faction, location, "repeat" in flags, "invisible" in flags, source, dest, " | ".join(waypoints), " | ".join(sorted(goals)), " | ".join(payment)))
        if len(payment) == 1 and int(payment[0]) > 0:
            rewards[phase].append((x, int(payment[0])))
        for npc in x.children_named("npc"):
            for child in npc.children_named("ship") + npc.children_named("fleet"):
                if len(child.tokens) >= 2 and not child.children and child.tokens[1] not in indexes[child.key]:
                    issue("error" if args.vanilla else "revision", "unidad-inexistente", child, owner, child.tokens[1])
        if source and dest and "invisible" not in flags:
            patterns[(phase, source, dest, tuple(sorted(goals)))].append(x)
        for kind in ("source", "destination", "waypoint", "stopover"):
            for a in x.children_named(kind):
                if len(a.tokens) == 2 and a.tokens[1] not in indexes["system" if kind == "waypoint" else "planet"]:
                    issue("error" if args.vanilla else "revision", "lugar-inexistente", a, owner, a.tokens[1])
        for gate in x.children_named("to"):
            terms = list(conditions(gate))
            required, excluded = set(), set()
            bounds = defaultdict(list)
            for a, optional in terms:
                t = a.tokens
                if not optional and len(t) == 2 and a.key in {"has", "not"}:
                    (required if a.key == "has" else excluded).add(t[1])
                if not optional and a.key == "never" and gate.tokens[1:] == ("offer",):
                    issue("revision", "oferta-inaccesible", a, owner, "never en una condición obligatoria")
                if len(t) < 2:
                    continue
                if not optional and len(t) == 3 and t[1] in {">=", ">", "<=", "<", "==", "!="} and re.fullmatch(r"-?\d+", t[2]):
                    bounds[t[0]].append((t[1], int(t[2])))
                match = STATE.match(t[1])
                if match and a.key in {"has", "not"}:
                    dependency, status = match.groups()
                    dependencies.append((owner, dependency, status, a.key, gate.tokens[1], optional, a.path, a.line))
                    if dependency not in indexes["mission"]:
                        issue("error" if args.vanilla else "revision", "mision-inexistente", a, owner, dependency)
                    if gate.tokens[1] == "offer" and a.key == "has" and status == "done" and not optional:
                        mandatory[owner].add(dependency)
            for contradiction in required & excluded:
                issue("error", "condicion-contradictoria", gate, owner, contradiction)
            for name, comparisons in bounds.items():
                low = max((v + (op == ">") for op, v in comparisons if op in {">=", ">", "=="}), default=float("-inf"))
                high = min((v - (op == "<") for op, v in comparisons if op in {"<=", "<", "=="}), default=float("inf"))
                if low > high or low == high and ("!=", low) in comparisons:
                    issue("error", "intervalo-contradictorio", gate, owner, name)
        for a in x.children_named("deadline"):
            if len(a.tokens) != 3 or a.tokens[2] != "0" or len(waypoints) != 1:
                continue
            starts, ends = planet_systems[source], planet_systems[dest]
            if len(starts) == len(ends) == 1:
                d1 = hops(graph, next(iter(starts)), waypoints[0])
                d2 = hops(graph, waypoints[0], next(iter(ends)))
                if d1 is not None and d2 is not None and d1 + d2 > int(a.tokens[1]):
                    issue("revision", "plazo-hiperespacial", a, owner, f"{d1 + d2} saltos mínimos con hipermotor frente a {a.tokens[1]} días")
        if location == "job" and any(a.children_named("conversation") for a in x.children_named("on", "offer")):
            issue("error", "conversacion-oculta", x, owner, "El motor omite el diálogo de oferta de un contrato job")
        for a in x.children_named("description"):
            if payment and len(payment) == 1:
                value = re.search(r"(\d{1,3}(?:[ .,]\d{3})+|\d{4,})\s+cr[eé]ditos", a.tokens[-1], re.I)
                if value and "inversion" not in a.tokens[-1].lower() and int(re.sub(r"\D", "", value[1])) != int(payment[0]):
                    issue("revision", "recompensa-descrita", a, owner, f"{value[1]} descritos y {payment[0]} fijos")
    for group in rewards.values():
        if len(group) < 6:
            continue
        typical = median(value for _, value in group)
        for node, value in group:
            if value >= 4 * typical:
                issue("revision", "recompensa-atipica", node, node.tokens[1], f"{value} créditos; mediana del archivo {typical:g}")
    for pattern in patterns.values():
        if len(pattern) >= 4 and len({a.tokens[1] for a in pattern}) >= 4:
            issue("revision", "patron-repetido", pattern[0], pattern[0].tokens[1], f"{len(pattern)} misiones de este módulo comparten origen, destino y objetivos")

    visited, visiting = set(), set()
    def visit(name):
        if name in visiting:
            issue("error", "dependencia-circular", missions[name], name, "Ciclo de requisitos directos de finalización")
            return
        if name in visited:
            return
        visiting.add(name)
        for dep in sorted(mandatory[name] & missions.keys()):
            visit(dep)
        visiting.remove(name)
        visited.add(name)

    for name in sorted(missions):
        visit(name)
    for x in local:
        owner = x.tokens[1] if len(x.tokens) > 1 else x.key
        for y in x.walk():
            t = y.tokens
            if y.key not in VISIBLE and not (x.key in {"mission", "news", "start"} and len(t) == 1 and y.key not in CONTAINERS and any(ch.isspace() for ch in y.key)):
                continue
            value = t[-1]
            if not value.isascii():
                issue("revision", "texto-no-ascii", y, owner, value[:130])
            if DEVELOPER.search(value):
                issue("revision", "lenguaje-de-desarrollo", y, owner, value[:130])
    args.out.mkdir(parents=True, exist_ok=True)
    write_csv(args.out / "inventario_misiones.csv", ("id", "nombre", "archivo", "linea", "modulo", "faccion_inferida", "oferta", "repeat_motor", "invisible", "origen", "destino", "escalas_sistema", "objetivos", "creditos_fijos"), inventory)
    write_csv(args.out / "dependencias_misiones.csv", ("mision", "dependencia", "estado", "operador", "fase", "en_or", "archivo", "linea"), dependencies)
    write_csv(args.out / "problemas_detectados.csv", ("nivel", "tipo", "archivo", "linea", "id", "evidencia"), sorted(issues))
    summary = {"roots": dict(Counter(a.key for a in local)), "missions": len(inventory),
               "dependencies": len(dependencies), "objectives": dict(objectives),
               "findings": dict(Counter(a[1] for a in issues)),
               "errors": sum(a[0] == "error" for a in issues)}
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True))
    return int(args.strict and summary["errors"] > 0)


if __name__ == "__main__":
    raise SystemExit(main())
