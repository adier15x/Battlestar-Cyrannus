#!/usr/bin/env python3
"""Inventario de puertos, noticias e imágenes de datos Endless Sky 0.11.4."""
import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict, deque
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "campaign_evolution"))
from auditar import parse

CAPS = {"aterrizaje": (720, 360), "puerto": (720, 360),
        "dialogo": (540, 360), "retrato": (136, 120)}
ASSET_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
DEFERRED_FOLDERS = {"land", "thumbnail", "outfit", "scene", "star", "planet"}
DEVELOPER_TEXT = re.compile(
    r"segun lo solicitado|en esta actualizacion|se ha implementado|"
    r"pendiente de implementar|\bplaceholder\b|\(BSG\)|"
    r"riesgo de navegacion:\s*\d/\d|organiza el trafico de|visita el puerto para",
    re.IGNORECASE
)


def playable_port_text(nodes):
    for node in nodes:
        if node.key == "planet":
            for child in node.children:
                if child.key in {"description", "display name", "spaceport"}:
                    yield from child.tokens[1:]
                if child.key == "port":
                    for paragraph in child.children_named("description"):
                        yield from paragraph.tokens[1:]
        if node.key == "news":
            for field in node.children_named("message") + node.children_named("name"):
                for words in field.children_named("word"):
                    for line in words.children:
                        yield from line.tokens


def context(node):
    return " ".join(node.tokens) + (" {" + "; ".join(context(c) for c in node.children) + "}" if node.children else "")


def variants(roots):
    catalog = defaultdict(dict)
    for root in roots:
        if not root:
            continue
        for path in sorted((root / "images").rglob("*")):
            if path.suffix.lower() not in ASSET_EXTENSIONS:
                continue
            name = path.relative_to(root / "images").with_suffix("").as_posix()
            scale = 2 if "@2x" in name else 1
            name = re.sub(r"(?:@[12]x|@sw|[+~=\-]\d*)+$", "", name)
            catalog[name][scale, path.name] = path
    return catalog


def refs(nodes):
    def visit(node, parents):
        t = node.tokens
        offset = 1 if t[0] == "add" else 0
        key = t[offset] if len(t) > offset else ""
        values = t[offset + 1:]
        if key == "landscape" and values:
            yield node, "puerto" if "port" in parents else "aterrizaje", values[0]
        if key == "scene" and values:
            yield node, "dialogo", values[0]
        if key == "portrait":
            for value in values:
                yield node, "retrato", value
            for child in node.children:
                yield child, "retrato", child.tokens[0]
        if key == "thumbnail" and "start" in parents and values:
            yield node, "inicio", values[0]
        for child in node.children:
            yield from visit(child, parents + (key,))
    for node in nodes:
        yield from visit(node, ())


def table(path, headers, rows):
    with path.open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(headers)
        writer.writerows(rows)


def selected(filter_node, name, systems, gov):
    """Candidatos estáticos a partir de filtros explícitos de ubicación."""
    if filter_node is None:
        return False
    explicit = False
    for key, values in (("planet", {name}), ("system", systems), ("government", {gov})):
        terms = {s for child in filter_node.children_named(key) for s in child.tokens[1:]}
        if terms:
            explicit = True
            if not terms & values:
                return False
    return explicit


def jump_distance(links, origin, destination):
    queue = deque((system, 0) for system in origin)
    visited = set(origin)
    while queue:
        system, jumps = queue.popleft()
        if system in destination:
            return jumps
        for linked in links[system] - visited:
            visited.add(linked)
            queue.append((linked, jumps + 1))
    return None


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--repo", type=Path, required=True)
    cli.add_argument("--vanilla", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--strict", action="store_true", help="Falla ante errores de Living Ports")
    args = cli.parse_args()
    local = list(parse(args.repo, []))
    vanilla = list(parse(args.vanilla, []))
    all_data = vanilla + local
    ports, systems, placed = defaultdict(list), defaultdict(list), defaultdict(set)
    dynamic, market, military = defaultdict(list), defaultdict(dict), defaultdict(set)
    links = defaultdict(set)
    for node in all_data:
        if len(node.tokens) < 2:
            continue
        key, name = node.tokens[:2]
        if key == "planet":
            ports[name].append(node)
        if key == "system":
            systems[name].append(node)
            for child in node.walk():
                tokens = child.tokens[1:] if child.key == "add" else child.tokens
                if len(tokens) == 2 and tokens[0] == "object":
                    placed[tokens[1]].add(name)
            for child in node.children:
                t = child.tokens[1:] if child.key == "add" else child.tokens
                if not t:
                    continue
                if t[0] == "trade" and len(t) >= 3:
                    market[name][t[1]] = t[2]
                if t[0] == "fleet" and len(t) >= 2:
                    military[name].add(t[1])
                if t[0] == "link" and len(t) == 2:
                    links[name].add(t[1])
                    links[t[1]].add(name)
                if t[:2] == ("remove", "link") and len(t) == 3:
                    links[name].discard(t[2])
                    links[t[2]].discard(name)
        if key == "event" and node in local:
            for child in node.children_named("planet") + node.children_named("system"):
                if len(child.tokens) >= 2:
                    dynamic[child.tokens[1]].append(name)
    names = {x.tokens[1] for x in local if x.key == "planet"}
    local_news = [x for x in local if x.key == "news"]
    missions = [x for x in local if x.key == "mission"]
    port_rows, news_rows, asset_rows = [], [], []
    stats = Counter()
    seen_desc, seen_port = Counter(), Counter()
    ports_with_news, services_by_planet = set(), {}
    for name in sorted(names):
        blocks = ports[name]
        data = [c for node in blocks for c in node.children]
        def values(key):
            return [c.tokens[1] for c in data if c.key == key and len(c.tokens) >= 2]
        p_systems = placed[name]
        by_system = [c.tokens[1] for s in p_systems for node in systems[s]
                     for c in node.children_named("government") if len(c.tokens) >= 2]
        government = (values("government") or by_system or [""])[-1]
        tags = [s for c in data if c.key == "attributes" for s in c.tokens[1:]]
        pblocks = [c for c in data if c.key in {"port", "spaceport"}]
        port = pblocks[-1] if pblocks else None
        visible = (values("display name") or [name])[-1]
        roles = {"refinery": "refinería", "mine": "minería", "research": "ciencia",
                 "shipyard": "astillero", "military": "militar", "trade": "comercial"}
        role = next((label for term, label in roles.items() if term in " ".join(tags + [name]).lower()),
                    "servicio civil" if port else "superficie o instalación limitada")
        if "academy" in name.lower():
            role = "academia"
        if any(s in name.lower() for s in ("mercy", "refuge", "shelter")):
            role = "refugio"
        planet_desc = values("description")
        port_desc = [c.tokens[1] for c in port.children_named("description") if len(c.tokens) >= 2] if port and port.key == "port" else list(port.tokens[1:]) if port else []
        seen_desc.update(planet_desc)
        seen_port.update(port_desc)
        stats["ports_with_text"] += bool(port_desc)
        news_enabled = port and (port.key == "spaceport" or bool(port.children_named("news")))
        if news_enabled:
            ports_with_news.add(name)
        services_by_planet[name] = (
            {s for item in port.children_named("services") for s in item.tokens[1:]} |
            {s.tokens[0] for item in port.children_named("services") for s in item.children}
            if port and port.key == "port" else {"all"} if port else set()
        )
        news = [n.tokens[1] for n in local_news if selected(next(iter(n.children_named("location")), None), name, p_systems, government)]
        linked = [m for m in missions if any(s.tokens[1:] == (name,) or selected(s, name, p_systems, government) for s in m.children_named("source"))]
        access = [context(c) for c in data if c.key in {"required reputation", "bribe", "wormhole", "to"}]
        services = [context(c) for c in port.children if c.key in {"services", "recharges", "to"}] if port else []
        if port and port.key == "spaceport":
            services.append("servicios de spaceport por defecto")
        service_names = [s for c in data if c.key in {"shipyard", "outfitter"} or c.tokens[:2] in {("add", "shipyard"), ("add", "outfitter")} for s in [" / ".join(c.tokens)]]
        assets = values("landscape") + [c.tokens[1] for c in (port.children if port else []) if c.key == "landscape"]
        stats["linked_planets"] += bool(p_systems)
        stats["news_enabled_ports"] += bool(news_enabled)
        stats["ports_with_explicit_news"] += bool(news and news_enabled)
        port_rows.append((name, visible, sorted(p_systems), government, role, services + service_names,
                          planet_desc, port_desc, assets, bool(news_enabled), len(news), news,
                          [m.tokens[1] for m in linked if not m.children_named("job") and not m.children_named("invisible")],
                          [m.tokens[1] for m in linked],
                          {s: market[s] for s in sorted(p_systems)}, {s: sorted(military[s]) for s in sorted(p_systems)},
                          access, sorted(set(dynamic[name] + [e for s in p_systems for e in dynamic[s]])), [f"{n.path}:{n.line}" for n in blocks if n.path.startswith("data/")]))
    for news in local_news:
        fields = [context(c) for c in news.children]
        news_rows.append((news.tokens[1], news.path, news.line, bool(news.children_named("to", "show")), fields))
    catalog = variants([args.vanilla, args.repo])
    usages = defaultdict(list)
    for node, role, name in refs(local):
        usages[(role, name)].append(f"{node.path}:{node.line}")
    for (role, name), locations in sorted(usages.items()):
        results = catalog[name]
        deferred = role in {"puerto", "retrato"} and name.split("/", 1)[0] in DEFERRED_FOLDERS
        stats["asset_deferred_without_request"] += deferred
        if not results:
            stats["asset_missing"] += 1
            asset_rows.append((role, name, "", 0, 0, 0, "ausente", locations, "", deferred))
        for (scale, filename), path in results.items():
            with Image.open(path) as im:
                w, h = im.size
                alpha = "A" in im.getbands() or "transparency" in im.info
                limit = CAPS.get(role)
                overflow = limit and (w / scale > limit[0] or h / scale > limit[1])
            asset_rows.append((role, name, filename, w, h, scale, "excede" if overflow else "dentro",
                               locations, alpha, deferred))
            stats["asset_over_limit"] += bool(overflow)
        stats["asset_roles"] += 1
    stats["planets"] = len(names)
    stats["planet_texts_unique"] = len(seen_desc)
    stats["port_texts_unique"] = len(seen_port)
    stats["planet_texts_duplicate_extra"] = sum(c - 1 for c in seen_desc.values())
    stats["port_texts_duplicate_extra"] = sum(c - 1 for c in seen_port.values())
    stats["news"] = len(news_rows)
    stats["news_conditional"] = sum(row[3] for row in news_rows)
    playable = list(playable_port_text(local))
    stats["visible_accented"] = sum(bool(re.search(r"[áéíóúüñ]", line, re.IGNORECASE)) for line in playable)
    stats["visible_developer_markers"] = sum(bool(DEVELOPER_TEXT.search(line)) for line in playable)
    issues = []
    new_data = [n for n in local if Path(n.path).name in {
        "living_ports_news.txt", "living_ports_voices.txt", "living_ports_states.txt", "living_ports_activity.txt"
    }]
    if new_data:
        known_events = {n.tokens[1] for n in all_data if n.key == "event" and len(n.tokens) > 1}
        for node in new_data:
            identifier = node.tokens[1]
            for child in node.walk():
                for value in child.tokens:
                    if not value.isascii():
                        issues.append(f"{identifier}: texto no ASCII en {child.path}:{child.line}")
                    if value.startswith("event: ") and value.removeprefix("event: ") not in known_events:
                        issues.append(f"{identifier}: evento desconocido {value}")
            if node.key == "news":
                locations = [s for f in node.children_named("location") for p in f.children_named("planet") for s in p.tokens[1:]]
                for name in locations:
                    if name not in ports_with_news or not placed.get(name):
                        issues.append(f"{identifier}: las noticias no son accesibles en {name}")
            elif node.key == "mission":
                sources = node.children_named("source")
                destinations = node.children_named("destination")
                if not sources or not destinations:
                    issues.append(f"{identifier}: falta origen o destino")
                    continue
                source, destination = sources[0].tokens[1], destinations[0].tokens[1]
                service = "job board" if node.children_named("job") else "offers missions"
                if not {"all", service} & services_by_planet.get(source, set()):
                    issues.append(f"{identifier}: falta el servicio {service} en {source}")
                if not placed.get(source) or not placed.get(destination):
                    issues.append(f"{identifier}: origen o destino ausente del mapa inicial")
                if service == "job board":
                    jumps = jump_distance(links, placed[source], placed[destination])
                    if jumps is None:
                        issues.append(f"{identifier}: no hay ruta inicial entre {source} y {destination}")
                    else:
                        stats["job_route_jumps_max"] = max(stats["job_route_jumps_max"], jumps)
                        stats["job_route_jumps_min"] = min(stats.get("job_route_jumps_min", jumps), jumps)
        stats["local_news_added"] = sum(n.key == "news" and n.tokens[1].startswith("BSG Port Report ") for n in new_data)
        stats["local_voices_added"] = sum(n.key == "news" and n.tokens[1].startswith("BSG Port Voice ") for n in new_data)
        stats["state_news_added"] = sum(n.key == "news" and n.tokens[1].startswith("BSG Port State ") for n in new_data)
        stats["encounters_added"] = sum(n.key == "mission" and not n.children_named("job") for n in new_data)
        stats["jobs_added"] = sum(n.key == "mission" and bool(n.children_named("job")) for n in new_data)
        stats["dated_events_added"] = sum(n.key == "event" and bool(n.children_named("date")) for n in new_data)
    stats["functional_issues"] = len(issues)
    for issue in issues:
        print(issue, file=sys.stderr)
    args.out.mkdir(parents=True, exist_ok=True)
    def encode(rows):
        return [tuple(json.dumps(value, ensure_ascii=False) if isinstance(value, (list, dict)) else value for value in row) for row in rows]
    table(args.out / "inventario_puertos.csv", ("id", "visible", "sistemas", "gobierno_faccion", "funcion_inferida", "servicios", "descripcion_planeta", "descripcion_puerto", "imagenes", "noticias_activadas", "noticias_candidatas", "noticias", "encuentros_visibles_candidatos", "misiones_candidatas", "mercado_sistema", "flotas_sistema", "acceso", "eventos_de_planeta_y_sistema", "fuentes"), encode(port_rows))
    table(args.out / "inventario_noticias.csv", ("id", "archivo", "linea", "condicional", "definicion"), encode(news_rows))
    table(args.out / "auditoria_imagenes.csv", ("uso", "recurso", "archivo", "ancho", "alto", "densidad",
           "diagnostico", "referencias", "alfa", "carga_diferida_sin_solicitud"), encode(asset_rows))
    print(json.dumps(stats, ensure_ascii=False, sort_keys=True))
    return bool(args.strict and (issues or stats["asset_missing"] or stats["asset_over_limit"]
                                 or stats["asset_deferred_without_request"]))


if __name__ == "__main__":
    raise SystemExit(main())
