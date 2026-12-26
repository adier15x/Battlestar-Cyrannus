"""Enumera ambos itinerarios y genera las formaciones de prueba a partir de los NPC."""
import argparse
import csv
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from auditar import parse


def route(side):
    colonial = side == "Colonial"
    b = "BSG " + side + " "
    veteran = "BSG33 " + side + " Veteran "
    yield f"BSG33 {side} Initial Report", 0
    for i in range(1, 7):
        yield f"BSG32 {side} Flight {i}", 0
    for suffix in (["Operaciones 01 Reconocimiento", "Operaciones 02 Correo", "Operaciones 03 Interceptacion"]
                   if colonial else ["Cylon 01 Reconnaissance", "Cylon 02 Sabotage", "Cylon 03 Assault"]):
        yield "BSG " + suffix, 0
    yield b + "Development 04", 0
    yield f"BSG32 {side} Light Assignment", 0
    for i in range(1, 9):
        if i == 3:
            yield f"BSG33 {side} Veteran Assignment", 1
        yield veteran + str(i), 1 if i <= 2 else 2
    yield f"BSG32 {side} Escort Assignment", 2
    yield f"BSG JU {side} Archive", 3
    for i in ("01", "02", "03", "04", "05", "06A"):
        yield f"BSG Jano {side} {i}", 3
    for i in (1, 2):
        yield f"BSG Narrative {side} Service {i}", 3
    for i in (5, 6):
        yield b + f"Development 0{i}", 3
    for i in range(1, 5):
        yield f"BSG32 {side} Escort {i}", 3
    yield b + "Development 07", 3
    yield f"BSG14 {side} Line Assignment", 3
    for part in ("Exposure", "Evacuation" if colonial else "Custody", "Recovery", "Settlement", "Rebuild"):
        yield f"BSG JU {side} {part}", 4
    for i in range(8, 22):
        arc = "Ghost" if i <= 11 else "Siege" if i <= 16 else "Lost Routes"
        yield b + f"{arc} {i:02}", 4
    for part in ["Vault Nine Plans", "Archive Approach", "Archive Recovery"]:
        yield b + part, 4
    for arc, total in (("Undertow Prelude", 3), ("Front", 4), ("Changing Front", 5)):
        for i in range(1, total + 1):
            yield b + f"{arc} {i}", 4
    yield b + "Three Lights Save Bridge", 4
    zk = "BSG ZK " + side + " "
    yield zk + "Rupture", 4
    yield b + "Undertow 22", 4
    yield zk + ("Evacuation" if colonial else "Separation"), 4
    for part in ["Undertow 23", "Undertow 24", "Vault Sortie 1", "Vault Sortie 2"]:
        yield b + part, 4
    yield "BSG ZK Reopen Study", 4
    yield zk + "Other Shore", 4
    yield b + "Undertow 25", 4
    yield "BSG ZK Contain Expedition", 4
    yield "BSG ZK Close Crossing", 4


HULLS = {
    "Colonial": ["Colonial Viper", "Colonial Viper (Advanced)", "Colonial Viper Mk VII (Advanced)",
                 "Colonial Scythe", "Colonial Aesir", "Colonial Battlestar"],
    "Cylon": ["Cylon Raider", "Cylon Raider (Advanced)", "Cylon War Raider (Advanced)",
              "Cylon Banshee", "Cylon Fenrir", "Cylon Basestar"],
}


def value(node, key):
    return next((c.tokens[1] for c in node.children_named(key) if len(c.tokens) > 1), "")


def formation(mission, side, alternative, done, wing):
    enemy = "BSG Cylon" if side == "Colonial" else "BSG Colonial"
    flags = {"hold", "challenge", "scuttled", "sealed logs", "broadcast"}
    if alternative:
        flags = {"advance", "truce", "narrows supply route", "public proof", "public hearing", "silent"}
    flags.update({"needle crossing veterans", "assigned", "resolved"})
    if f"BSG {side} Siege 15" in done:
        flags.add("patch dead" if side == "Colonial" else "murmur dead")

    def active(key):
        if key.endswith(": done"):
            return key[:-6] in done
        if key == f"bsg wing {side.lower()} assigned":
            return True
        return any(key.endswith(" " + f) for f in flags)

    blue, red = [], []
    for npc in mission.children_named("npc"):
        if not wing and npc.children_named("to", "despawn"):
            continue  # Alas persistentes opcionales
        conditions = npc.children_named("to", "spawn")
        if any(active(node.tokens[1]) != (node.key == 'has')
               for cond in conditions for node in cond.children if node.key in ('has', 'not')):
            continue
        goals = set(npc.tokens[1:])
        gov = value(npc, "government")
        traits = {s for p in npc.children_named("personality") for s in p.tokens[1:]}
        if 'derelict' in traits and "assist" not in goals:
            continue
        if gov in {enemy, "BSG The Undertow", "BSG Unknown Sleeper", "BSG Archive Wardens", "BSG Jano Cell", "BSG Janus Directorate"}:
            role = 'B' if goals & {'disable', 'board'} else 'E' if 'kill' in goals else 'R'
            group = red
        elif gov in {"BSG Survey Target", "BSG Wayfarer Lockdown"}:
            continue
        else:
            role = ('D' if 'assist' in goals else 'C' if 'save' in goals and 'timid' in traits
                    else 'S' if 'save' in goals else 'A')
            group = blue
        group.extend(role + ship.tokens[1] for ship in npc.children_named("ship"))
    if red and not any(r[0] in "EB" for r in red):
        red = ["E" + r[1:] for r in red]
    return blue + red if red else []



def checkpoints(missions, events, out):
    # Se simulan los resultados favorables entre escalas. Los nodos de oferta y aceptación
    # se evalúan después en el motor, sin marcar la propia etapa como superada.
    for side, hulls in HULLS.items():
        key = side.lower()
        marks = f"bsg {key} military marks"
        state = {"bsg33 native purchase start": 1, "bsg start " + key: 1}
        choices = {"Light Assignment": f"bsg32 {key} advanced assigned",
                   "Veteran Assignment": f"bsg33 {key} veteran assigned",
                   "Escort Assignment": f"bsg32 {key} escort certified",
                   "Line Assignment": f"bsg14 {key} line assigned"}

        def apply(root):
            for node in root.children:
                t = node.tokens
                if node.key in ("set", "clear"):
                    state[t[1]] = int(node.key == "set")
                elif node.key == "event" and t[1] in events:
                    state["event: " + t[1]] = 1
                    apply(events[t[1]])
                elif node.key == marks and t[1] == "+=":
                    state[marks] = state.get(marks, 0) + int(t[2])
                elif node.key.endswith("systems held") and t[1] == "=":
                    state[node.key] = int(t[2])

        with (out/f"{side}.in").open("w", encoding="utf8") as f:
            last = {}
            for name, level in route(side):
                m = missions[name]
                item = "BSG Industrial Espectrometro de manifiestos Aduana" if level == 4 else ""
                delta = [f"{k}={v}" for k, v in state.items() if last.get(k) != v]
                print("?"+name, hulls[level], item, *delta, sep="\t", file=f)
                last = state.copy()
                bridge = name.endswith(("Save Bridge", "Reopen Study", "Contain Expedition", "Close Crossing"))
                for block in m.children_named("on", "offer" if bridge else "complete"):
                    apply(block)
                if not bridge:
                    state[name+": done"] = 1
                for suffix, flag in choices.items():
                    if name.endswith(suffix):
                        state[flag] = 1
                if name.endswith("Flight 1"):
                    state[f"bsg wing {key} assigned"] = 1
                if name == f"BSG Jano {side} 05":
                    state[f"bsg jano {key} decision"] = 1


def sensors(missions, out):
    # Casos independientes. Los requisitos ajenos al sensor se dan por satisfechos.
    ids = (HERE / "sensores.tsv").read_text(encoding="utf8").splitlines()
    with (out / "sensores.in").open("w", encoding="utf8") as f:
        for line in ids:
            name, kind = line.split("\t")
            m = missions[name]
            flags = {}
            for block in m.children_named("to", "accept"):
                for node in block.children:
                    t = node.tokens
                    if node.key in ("has", "not"):
                        flags[t[1]] = int(node.key == "has")
                    elif node.key.endswith("prisoners"):
                        flags[t[0]] = int(t[2])
            original = kind.title() + " Scanner"
            opposite = "Outfit Scanner" if kind == "cargo" else "Cargo Scanner"
            other = ("BSG Industrial Espectrometro de manifiestos Aduana" if kind == "cargo"
                     else "BSG Colonial DRADIS Pasivo")
            for item in (original, other, "BSG Cylon DRADIS Integrado", opposite, "@" + original, ""):
                print("?" + name, "Colonial Vanir", item, *(f"{k}={v}" for k, v in flags.items()), sep="\t", file=f)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--seeds", type=int, default=5)
    parser.add_argument("--ragnar", type=int, default=20)
    parser.add_argument("--repo", type=Path, default=HERE.parents[2])
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    data = list(parse(args.repo, []))
    missions = {n.tokens[1]: n for n in data if n.key == "mission"}
    events = {n.tokens[1]: n for n in data if n.key == "event"}
    checkpoints(missions, events, args.out)
    sensors(missions, args.out)
    with (args.out/"ruta.tsv").open("w", encoding="utf8") as table, (args.out/"escenarios.tsv").open("w", encoding="utf8") as cases:
        rows = csv.writer(table, delimiter="\t", lineterminator="\n")
        rows.writerow(["ruta", "paso", "id", "nombre", "origen", "destino", "objetivos", "insignia", "escenarios"])
        for side, hulls in HULLS.items():
            done = set()
            for i, (name, level) in enumerate(route(side), 1):
                m = missions[name]
                goals = sorted({goal for c in m.children_named('npc') for goal in c.tokens[1:]})
                groups = []
                for alt, wing in ((False, False), (True, False), (False, True), (True, True)):
                    units = formation(m, side, alt, done, wing)
                    if not units or units in groups:
                        continue
                    groups.append(units)
                    runs = args.ragnar if name.endswith(("Development 07", "Siege 15")) else args.seeds
                    models = [hulls[level], hulls[level + 1]]
                    if name.endswith("Development 07"):
                        models.append(hulls[level] + " (Advanced)")
                    for hull in models:
                        for seed in range(42, 42 + runs):
                            print(name + "#" + str(len(groups)), hull, seed, "P"+hull, *units, sep="\t", file=cases)
                done.add(name)
                rows.writerow([side, i, name, value(m,"name"), value(m,"source"), value(m,"destination"),
                               ", ".join(goals), hulls[level], len(groups)])


if __name__ == "__main__":
    main()
