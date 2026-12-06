#!/usr/bin/env python3
"""Audita la fábrica nativa y construye comparaciones de combate reproducibles."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys

EW = Path(__file__).resolve().parents[1] / "electronic_warfare/01_auditoria/herramientas"
sys.path.insert(0, str(EW))
from auditar import csv_read, csv_write, dumped, files, index, num

CAPACITIES = ("outfit space", "weapon capacity", "engine capacity", "gun ports", "turret mounts")
MATCHES = (
    ("persecucion", "Colonial Viper", "Cylon Raider"),
    ("interceptor contra asalto", "Colonial Viper Mk VII", "Cylon Marauder"),
    ("reconocimiento", "Colonial Raptor", "Cylon Heavy Raider"),
    ("mando contra multiproposito", "Colonial Glaive", "Cylon Liche"),
    ("escolta cercana", "Colonial Maul", "Cylon Wraith"),
    ("escolta flexible", "Colonial Halberd", "Cylon Spectre"),
    ("escolta de mando moderna", "Colonial Glaive (Advanced)", "Cylon Spectre (Advanced)"),
    ("linea", "Colonial Aesir", "Cylon Fenrir"),
    ("mando de linea", "Colonial Vanir", "Cylon Hel"),
    ("capitales", "Colonial Battlestar", "Cylon Basestar"),
    ("cruceros de misiles", "Colonial Janus", "Cylon Phobos"),
    ("escolta de convoy", "Colonial Adamant", "Cylon Banshee"),
)
# Fracciones de impactos constantes. No representan la precisión que logra la IA.
PROFILES = (("maniobra", .40, 300, .65), ("intercambio", .72, 165, .35),
            ("distancia", .56, 600, .2), ("demanda alta", 1., 165, 1.))
STATS = ("cost", "shields", "hull", "speed", "accel", "turn", "energy generation",
         "max energy usage", "idle/max heat", "max heat generation", "max heat dissipation")
MODULES = "data/electronic_warfare02.txt:"
CHANNEL = "bsg ew "
CAPACITY = "bsg computer capacity"
ALTERNATIVES = (
    ("proteccion colonial", "Colonial Glaive", "Cylon Liche",
     ("BSG Colonial Defensa Hermes", "BSG Colonial Direccion de Tiro Artemis"), ()),
    ("generacion colonial", "Colonial Glaive", "Cylon Liche",
     ("BSG Colonial Auxiliary Power Module",), ()),
    ("reserva cylon", "Cylon Spectre", "Colonial Halberd",
     ("BSG Cylon Recuperacion de Red", "BSG Cylon Reserva de Nodo"), ()),
    ("control termico cylon", "Cylon Spectre", "Colonial Halberd",
     ("BSG Cylon Recuperacion de Red", "BSG Cylon Gestor Termico"), ()),
    ("reactor compacto de mando", "Colonial Glaive", "Cylon Liche", ("S3 Thermionic",), ("Fission Reactor",)),
    ("reactor compacto auxiliar", "Colonial Glaive", "Cylon Liche",
     ("S3 Thermionic", "BSG Colonial Auxiliary Power Module"), ("Fission Reactor",)),
    ("reactor compacto con reserva", "Cylon Spectre", "Colonial Halberd",
     ("S3 Thermionic", "BSG Cylon Reserva de Nodo"), ("Fission Reactor",)),
    ("pulso frontal", "Colonial Rhino", "Cylon Marauder", ("BSG Colonial Proyector de Impulsos",),
     ("Tornado Light Autocannon",)),
)


def read(path, key):
    return {r[key]: r for r in csv_read(path)}


def export(repo, engine, resources, out):
    out.mkdir(parents=True, exist_ok=True)
    native = out / "native"
    native.mkdir(exist_ok=True)
    # Use the verified estimator for inheritance and its native stock exports.
    subprocess.run([sys.executable, str(EW / "auditar.py"), str(repo), "--resources", str(resources),
                    "--native-dir", str(native), "--engine", str(engine), "--out", str(out)], check=True)
    from tempfile import TemporaryDirectory
    with TemporaryDirectory(prefix="cyrannus-combate-") as directory:
        config = Path(directory)
        (config / "plugins").mkdir()
        (config / "plugins/Battlestar-Cyrannus").symlink_to(repo, target_is_directory=True)
        with (native / "native-weapons.csv").open("w", encoding="utf-8") as stream:
            subprocess.run([str(engine), "-r", str(resources), "-c", str(config), "--weapons"],
                           stdout=stream, check=True)


def family_role(row, native):
    family = row["familia"]
    words = set(re.findall(r"[a-z]+", family.lower()))
    name = row["id"].lower()
    if words & {"raptor", "glaive", "spectre", "vanir", "hel"} or {"heavy", "raider"} <= words:
        return "mando y reconocimiento"
    if any(s in family.lower() for s in ("rhino", "marauder", "maul", "wraith", "jotunn", "jormung")):
        return "asalto"
    if any(s in family.lower() for s in ("viper", "raider", "scythe", "banshee", "aesir", "fenrir")):
        return "intercepcion"
    if any(s in family.lower() for s in ("halberd", "liche", "gungnir", "nidhogg", "raven", "malefactor")):
        return "multiproposito"
    if num(native.get("fighter bays", "0")) + num(native.get("drone bays", "0")) >= 3:
        return "portanaves"
    if any(word in name for word in ("mining", "miner", "minera", "refinery", "extraction")):
        return "extraccion"
    return {"Fighter": "caza", "Drone": "dron", "Transport": "transporte",
            "Light Freighter": "carga", "Heavy Freighter": "carga",
            "Light Warship": "patrulla", "Medium Warship": "escolta", "Heavy Warship": "linea",
            "Utility": "servicio"}.get(row["categoria"], "especial")


def inventory(raw):
    data = read(raw / "inventario_naval.csv", "id")
    effective = read(raw / "configuraciones_efectivas.csv", "id")
    native = read(raw / "native/native-ships.csv", "model")
    for name, row in data.items():
        stock = effective[name]
        measured = native.get(name, {})
        attrs = json.loads(stock["atributos_efectivos"])
        base = json.loads(stock["atributos_casco"])
        mass = attrs.get("mass", 0)
        role = family_role(row, measured)
        fields = {k: num(measured.get(k, stock.get(k) or "0")) for k in STATS}
        # El exportador oficial imprime movimiento nominal sin multiplicadores.
        fields["accel"] *= (1 + attrs.get("acceleration multiplier", 0)) * (1 + attrs.get("inertia reduction", 0))
        fields["turn"] *= (1 + attrs.get("turn multiplier", 0)) * (1 + attrs.get("inertia reduction", 0))
        yield {
            **row, "rol_combate": role, **fields, "masa_cargada": mass,
            "energia_reserva": attrs.get("energy capacity", 0), "escudo_regenerado_s": stock["shield generation"],
            "casco_reparado_s": stock["hull repair"], "baias_efectivas": stock["bahias"],
            "monturas": stock["monturas"], "monturas_declaradas": stock["armamento_declarado_en_monturas"],
            "capacidad_informatica": base.get(CAPACITY, 0), "capacidad_informatica_libre": attrs.get(CAPACITY, 0),
            "canales_casco": dumped({k: v for k, v in base.items() if k.startswith(CHANNEL)}),
            "canales_libres": dumped({k: v for k, v in attrs.items() if k.startswith(CHANNEL)}),
            "resistencias": dumped({k: v for k, v in attrs.items() if " protection" in k or " resistance" in k}),
            "espacio_libre": dumped({k: attrs.get(k, 0) for k in CAPACITIES}),
            "atributos_efectivos": stock["atributos_efectivos"],
            "atributos_casco": stock["atributos_casco"], "divergencia_nativa": stock["divergencias"],
        }


def items(repo, resources, raw, ships):
    nodes = files(resources, False) + files(repo, True)
    outfits, _, _, roots = index(nodes)
    native = read(raw / "native/native-weapons.csv", "name")
    native_items = read(raw / "native/native-outfits.csv", "name")
    sold = defaultdict(set)
    stock = Counter()
    for row in ships:
        stock.update(json.loads(row["equipo_efectivo"]))
    for node in roots["outfitter"]:
        for child in node.children:
            if len(child.t) == 1:
                sold[child.t[0]].add(node.t[1])
    equipped = set(stock) | {name for _, _, _, additions, removals in ALTERNATIVES for name in additions + removals}
    rows = {}
    for name, item in sorted(outfits.items()):
        if not item.local and name not in equipped:
            continue
        a = item.attrs
        w = native.get(name, {})
        kind = item.meta.get("category", "")
        if item.weapon and not kind:
            kind = "Submunicion"
        rows[name] = {
            "id": name, "visible": item.meta.get("display name", name), "categoria": kind,
            "origen": "complemento" if item.local else "motor", "precio": item.meta.get("cost", 0),
            "masa": item.meta.get("mass", 0), "espacio": -a.get("outfit space", 0),
            "espacio_armas": -a.get("weapon capacity", 0), "espacio_motor": -a.get("engine capacity", 0),
            "capacidad_informatica": -a.get(CAPACITY, 0),
            "canal": next((k for k in a if k.startswith(CHANNEL)), ""),
            "serie_ew": any(s.startswith(MODULES) for s in item.sites),
            "licencias": dumped(sorted(item.licenses)), "venta": dumped(sorted(sold[name])),
            "unidades_de_fabrica": stock[name], "fuente": " | ".join(item.sites),
            "recarga_ticks": w.get("reload", ""), "rafaga": w.get("burst count", ""),
            "alcance": w.get("range", ""), "disparos_s": w.get("shots/second", ""),
            "energia_s_disparo": w.get("energy/s", ""), "calor_s_disparo": w.get("heat/s", ""),
            "escudo_dps": w.get("shield/s", ""), "casco_dps": w.get("hull/s", ""),
            "interferencia_s": w.get("scrambling dmg/s", ""), "ion_s_unidades": w.get("ion dmg/s", ""),
            "disrupcion_s": w.get("disruption dmg/s", ""), "ralentizacion_s": w.get("slow dmg/s", ""),
            "descarga_s_unidades": w.get("discharge/s", ""), "perforacion": w.get("piercing", ""),
            "dispersion_grados": (item.weapon.get("inaccuracy") or [""])[0],
            "antimisil": (item.weapon.get("anti-missile") or [""])[0],
            "municion": (item.weapon.get("ammo") or [""])[0],
            "unidades_municion_disparo": (item.weapon.get("ammo", []) + [1, 1])[1],
            "atributos": dumped(a), "arma": dumped(item.weapon),
            "exportado_por_motor": name in native_items or bool(w),
        }
    return rows


def compatible(ship, item, replace=None):
    attrs = json.loads(ship["atributos_efectivos"])
    incoming = json.loads(item["atributos"])
    removed = json.loads(replace["atributos"]) if replace else {}
    costs = set(CAPACITIES) | {CAPACITY} | {k for k in incoming if k.startswith(CHANNEL)}
    return all(attrs.get(k, 0) - removed.get(k, 0) + incoming.get(k, 0) >= -1e-6 for k in costs)


COMPUTER_JOB = (
    "lectura de equipo", "protección previa al impacto", "generación continua",
    "giro", "minería", "reparación continua", "seguimiento de torretas", "pulso ion e interferencia",
    "lectura de carga, equipo y táctica", "recuperación activa", "reserva energética",
    "aceleración", "minería y lectura táctica", "refrigeración activa",
    "reparación tras pausa", "pulso de escudo, disrupción y frenado",
)


def computers(equipment, ships):
    # El orden funcional sigue el índice original por facción.
    names = tuple(name for side in ("Colonial", "Cylon") for name in (
        ("DRADIS Pasivo","Defensa Hermes","Auxiliary Power Module","Navegacion Inercial",
         "Mineral Analysis Module","Control de Cubierta","Direccion de Tiro Artemis","Proyector de Impulsos") if side == "Colonial" else
        ("DRADIS Integrado","Recuperacion de Red","Reserva de Nodo","Vector Harpy",
         "Analizador Mineral de Red","Gestor Termico","Mantenimiento Grav","Emisor de Fase")
    ))
    for index, (name, function) in enumerate(zip(names, COMPUTER_JOB, strict=True)):
        side = "Colonial" if index < 8 else "Cylon"
        row = equipment[f"BSG {side} {name}"]
        attrs = json.loads(row["atributos"])
        empty = [s["id"] for s in ships if compatible(s, row)]
        yield {**row, "faccion": side, "funcion_efectiva": function,
               "generacion_s": 60 * attrs.get("energy generation", 0),
               "reserva": attrs.get("energy capacity", 0), "consumo_base_s": 60 * attrs.get("energy consumption", 0),
               "calor_base_s": 60 * attrs.get("heat generation", 0),
               "capacidad_compatible_en_fabrica": len(empty), "cascos_con_hueco_directo": dumped(empty),
               "acumulable_mismo_casco": any(json.loads(s["atributos_casco"]).get(row["canal"], 0) > 1 for s in ships)}


def accuracy_value(row):
    return num(row["dispersion_grados"])


def dominates(a, b, axes):
    edges = [direction * (float(a[key]) - float(b[key])) for key, direction in axes]
    return all(v >= -1e-6 for v in edges) and any(v > 1e-6 for v in edges)


def dominance(ships, equipment):
    gear = [r for r in equipment.values() if r["origen"] == "complemento" and r["escudo_dps"]
            and not r["antimisil"] and not r["municion"] and not r["serie_ew"]]
    axes = (("precio", -1), ("escudo_dps", 1), ("casco_dps", 1), ("alcance", 1), ("masa", -1),
            ("espacio", -1), ("energia_s_disparo", -1), ("calor_s_disparo", -1), ("perforacion", 1))
    for target in gear:
        key = target["id"].replace("-P ", " ")
        peer = equipment.get(key)
        if key != target["id"] and peer and dominates(peer, target, axes) and accuracy_value(peer) <= accuracy_value(target):
            yield {"tipo": "arma", "dominante": key, "dominada": target["id"],
                   "criterio": "par estandar/P, dano, alcance, dispersion inicial y costes", "confianza": "cribado"}
    for target in ships:
        match = re.fullmatch(r"(.+) \(Advanced\)", target["id"])
        if not match:
            continue
        peer = next((ship for ship in ships if ship["id"] == match[1]), None)
        if peer is None:
            continue
        axes = (("shields", 1), ("hull", 1), ("speed", 1), ("accel", 1), ("turn", 1),
                ("capacidad_informatica", 1), ("energy generation", 1), ("energia_reserva", 1))
        if dominates(target, peer, axes):
            yield {"tipo": "nave", "dominante": target["id"], "dominada": peer["id"],
                   "criterio": "mismo linaje, ejes de casco, sin corregir precio ni licencia", "confianza": "cribado"}


@dataclass
class Profile:
    shield_dps: float = 0
    hull_dps: float = 0
    active_energy: float = 0
    active_heat: float = 0
    shots: float = 0
    ion: float = 0
    scramble: float = 0
    disrupt: float = 0
    slow: float = 0
    discharge: float = 0
    ammo_seconds: float = math.inf


def offensive(ship, equipment, distance, contact):
    outfitted = json.loads(ship["equipo_efectivo"])
    ammo_users = Counter()
    total = Profile()
    for name, count in outfitted.items():
        weapon = equipment.get(name)
        if not weapon or not weapon["escudo_dps"] or weapon["antimisil"]:
            continue
        shots = num(weapon["disparos_s"]) * count
        if num(weapon["alcance"]) < distance:
            continue
        ammo = weapon["municion"]
        if ammo and not outfitted.get(ammo):
            continue
        if ammo:
            ammo_users[ammo] += shots * int(float(weapon["unidades_municion_disparo"])) * contact
        for field, key in (
            ("shield_dps", "escudo_dps"), ("hull_dps", "casco_dps"), ("ion", "ion_s_unidades"),
            ("scramble", "interferencia_s"), ("disrupt", "disrupcion_s"),
            ("slow", "ralentizacion_s"), ("discharge", "descarga_s_unidades"),
            ("active_energy", "energia_s_disparo"), ("active_heat", "calor_s_disparo")
        ):
            setattr(total, field, getattr(total, field) + num(weapon[key]) * count)
        total.shots += shots
    total.ammo_seconds = min((outfitted[ammo] / rate for ammo, rate in ammo_users.items()), default=math.inf)
    return total


def estimate(attacker, target, equipment, contact, distance, throttle):
    profile = offensive(attacker, equipment, distance, contact)
    attrs = json.loads(attacker["atributos_efectivos"])
    passive_energy = 60 * (
        attrs.get("energy consumption", 0) + throttle *
        (attrs.get("thrusting energy", 0) + attrs.get("turning energy", 0))
    )
    reserve_deficit = passive_energy + profile.active_energy * contact - attacker["energy generation"]
    reserve_seconds = attacker["energia_reserva"] / reserve_deficit if reserve_deficit > 0 else math.inf
    resting_heat = 60 * (attrs.get("heat generation", 0) - attrs.get("cooling", 0))
    thermal_output = max(0, resting_heat + profile.active_heat * contact + 60 * throttle * (
        attrs.get("thrusting heat", 0) + attrs.get("turning heat", 0)
    ))
    shell = float(target["shields"])
    structure = float(target["hull"])
    shield_dps = profile.shield_dps * contact
    hull_dps = profile.hull_dps * contact
    effective_shield = shield_dps - float(target["escudo_regenerado_s"])
    effective_hull = hull_dps - float(target["casco_reparado_s"])
    full_time = ((shell / effective_shield if shell and effective_shield > 0 else 0)
                 + structure / effective_hull) if effective_hull > 0 and (not shell or effective_shield > 0) else math.inf
    budget = min(profile.ammo_seconds, reserve_seconds)
    # Fuera de la ventana presupuestaria el resultado es indeterminado.
    return dict(dps_escudo=shield_dps, dps_casco=hull_dps, segundos_escudo_casco=full_time,
                ventana_municion_s=profile.ammo_seconds, ventana_reserva_s=reserve_seconds,
                energia_balance_s=-reserve_deficit, calor_demanda_s=thermal_output,
                calor_disipacion_max_s=attacker["max heat dissipation"], proyectiles_s=profile.shots * contact,
                ion_indice_s=profile.ion * contact, interferencia_indice_s=profile.scramble * contact,
                disrupcion_indice_s=profile.disrupt * contact, ralentizacion_indice_s=profile.slow * contact,
                descarga_indice_s=profile.discharge * contact,
                resolucion="fuera de alcance o sin municion" if profile.shots == 0 else
                "por debajo de la regeneracion" if not math.isfinite(full_time) else
                "excede la primera reserva" if full_time > budget else "estimacion en ventana")


def refit(ship, installed, removed, equipment):
    stock = Counter(json.loads(ship["equipo_efectivo"]))
    attrs = Counter(json.loads(ship["atributos_efectivos"]))
    cost = ship["cost"]
    mass = ship["masa_cargada"]
    for name, delta in [(r, -1) for r in removed] + [(r, 1) for r in installed]:
        item = equipment[name]
        stock[name] += delta
        cost += delta * item["precio"]
        mass += delta * item["masa"]
        for key, value in json.loads(item["atributos"]).items():
            attrs[key] += delta * value
    limits = (*CAPACITIES, CAPACITY, *(k for k in attrs if k.startswith(CHANNEL)))
    if min(stock.values()) < 0 or any(attrs[k] < -1e-6 for k in limits):
        return None
    return {**ship, "equipo_efectivo": dumped({k: v for k, v in stock.items() if v}),
            "atributos_efectivos": dumped(dict(attrs)), "cost": cost, "energia_reserva": attrs["energy capacity"],
            "energy generation": 60 * (attrs["solar collection"] + attrs["energy generation"]),
            "max heat dissipation": 6 * attrs["heat dissipation"] * (mass + attrs["heat capacity"])}


def scenarios(ship_rows, equipment):
    ships = {s["id"]: s for s in ship_rows}
    for label, left, right in MATCHES:
        if left not in ships or right not in ships:
            continue
        for name, contact, distance, throttle in PROFILES:
            for a, b in ((left, right), (right, left)):
                yield {"escenario": label, "perfil": name, "atacante": a, "objetivo": b, "distancia_px": distance,
                       "fraccion_de_impactos": contact, "demanda_motor": throttle,
                       "coste_atacante": ships[a]["cost"], **estimate(ships[a], ships[b], equipment, contact, distance, throttle)}
    for label, a, b, installed, removed in ALTERNATIVES:
        build = refit(ships[a], installed, removed, equipment)
        for profile, contact, distance, throttle in PROFILES:
            yield {"escenario": label, "perfil": profile, "atacante": a, "objetivo": b,
                   "distancia_px": distance, "fraccion_de_impactos": contact, "demanda_motor": throttle,
                   "equipamiento_alternativo": dumped(installed), "retirado": dumped(removed),
                   **({"coste_atacante": build["cost"], **estimate(build, ships[b], equipment, contact, distance, throttle)}
                      if build else {"resolucion": "montura, canal, capacidad o espacio insuficiente"})}


def fleets(repo, ships):
    ship_index = {s["id"]: s for s in ships}
    for root in files(repo, True):
        if root.t[0] != "fleet" or len(root.t) < 2:
            continue
        for variant in (n for n in root.children if n.t[0] == "variant"):
            formation = {s.t[0]: int(num(s.t[1])) if len(s.t) > 1 else 1 for s in variant.children}
            small_craft, bays = Counter(), Counter()
            for name, count in formation.items():
                profile = ship_index.get(name)
                if profile:
                    kind = profile["categoria"]
                    if kind in ("Fighter", "Drone"):
                        small_craft[kind] += count
                    for bay, slots in json.loads(profile["baias_efectivas"]).items():
                        bays[bay] += count * slots
            yield {"flota": root.t[1], "origen": variant.site, "variante_peso": variant.t[1],
                   "naves": sum(formation.values()), "casco_por_tipo": dumped(formation),
                   "aeronaves": dumped(dict(small_craft)), "baias": dumped(dict(bays)),
                   "aeronaves_sin_bahia_en_grupo": sum((small_craft - bays).values()),
                   "referencias_externas": dumped(sorted(formation.keys() - ship_index.keys()))}


def phase(repo, resources, raw):
    ships = list(inventory(raw))
    gear = items(repo, resources, raw, ships)
    return (ships, gear, list(computers(gear, ships)), list(dominance(ships, gear)),
            list(scenarios(ships, gear)), list(fleets(repo, ships)))


def output(base, final, out):
    for name, table in zip(("inventario_naves", "inventario_equipamientos", "inventario_computadoras",
                            "configuraciones_dominantes", "resultados_simulaciones", "inventario_flotas"),
                           zip(base, final, strict=True), strict=True):
        old, new = table
        if isinstance(new, dict):
            new = new.values()
        rows = new if name in ("inventario_naves", "inventario_equipamientos", "inventario_computadoras") else (
            {"fase": side, **row} for side, phase_rows in (("base", old), ("final", new)) for row in phase_rows)
        csv_write(out, f"{name}.csv", rows)
    old = {r["id"]: r for r in base[0]}
    rows = []
    for row in final[0]:
        before = old[row["id"]]
        fields = (*STATS, "capacidad_informatica", "canales_casco", "equipo_efectivo", "escudo_regenerado_s",
                  "casco_reparado_s", "energia_reserva", "espacio_libre", "baias_efectivas")
        changed = {key: [before.get(key), row.get(key)] for key in fields if before.get(key) != row.get(key)}
        if changed:
            rows.append({"tipo": "nave", "id": row["id"], "rol": row["rol_combate"], "cambios": dumped(changed)})
    for name, row in final[1].items():
        before = base[1].get(name, {})
        changed = {k: [before.get(k), v] for k, v in row.items() if k not in ("fuente", "unidades_de_fabrica") and before.get(k) != v}
        if changed:
            rows.append({"tipo": "equipamiento", "id": name, "rol": row["categoria"], "cambios": dumped(changed)})
    csv_write(out, "comparacion_antes_despues.csv", rows)


def findings(result):
    ships, gear, computers_, dominance_, scenarios_, fleet_rows = result
    invalid = [s["id"] for s in ships if any(v < -1e-6 for v in json.loads(s["espacio_libre"]).values())
               or s["capacidad_informatica_libre"] < 0 or any(v < 0 for v in json.loads(s["canales_libres"]).values())]
    return {"naves": len(ships), "verificadas": sum(s["estado"] == "Verificada" for s in ships),
            "afiliaciones": dict(Counter(s["faccion"] for s in ships)), "equipamientos": len(gear),
            "armas": sum(bool(a["arma"] != "{}") for a in gear.values()), "computadoras": len(computers_),
            "configuraciones_invalidas": invalid, "dominancias": len(dominance_), "escenarios": len(scenarios_),
            "variantes_flota": len(fleet_rows), "flotas_con_variantes": len({r["flota"] for r in fleet_rows})}


def verify(base, final):
    old = {s["id"]: s for s in base[0]}
    ships = {s["id"]: s for s in final[0]}
    assert old.keys() == ships.keys(), "El conjunto de identificadores navales cambió."
    assert set(base[1]) == set(final[1]), "El conjunto de identificadores de equipamiento cambió."
    assert len(base[2]) == len(final[2]) == 16, "Falta una unidad de EW02."
    assert not findings(final)["configuraciones_invalidas"], findings(final)["configuraciones_invalidas"]
    for name, ship in ships.items():
        original = old[name]
        for key in ("baias_efectivas", "monturas_declaradas", "licencias"):
            assert ship[key] == original[key], f"{name}: cambió {key}"
        assert ship["idle/max heat"] < .85 or ship["idle/max heat"] <= original["idle/max heat"], name
        if original["estado"] == "Verificada":
            assert ship["estado"] == "Verificada", (name, ship["divergencia_nativa"])
    starters = ("Colonial Viper", "Cylon Raider", "Colonial Raptor (Artillery)", "Cylon Heavy Raider (Artillery)")
    assert all(ships[name]["cost"] <= 3_100_000 for name in starters), "Presupuesto inicial insuficiente."
    for label, ship, _, added, removed in ALTERNATIVES:
        assert refit(ships[ship], added, removed, final[1]), f"Configuración ilegal: {label}"
    fleet_base = {row["flota"] for row in base[5]}
    assert fleet_base == {row["flota"] for row in final[5]}, "Se eliminó una flota."


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--base", type=Path, required=True)
    cli.add_argument("--final", type=Path, required=True)
    cli.add_argument("--engine", type=Path, required=True)
    cli.add_argument("--resources", type=Path, required=True)
    cli.add_argument("--work", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--reuse-exports", action="store_true")
    cli.add_argument("--strict", action="store_true")
    args = cli.parse_args()
    os.environ.setdefault("ALSOFT_DRIVERS", "null")
    args.out.mkdir(exist_ok=True, parents=True)
    states = []
    for name, repo in (("base", args.base.resolve()), ("final", args.final.resolve())):
        raw = args.work / name
        if not args.reuse_exports:
            export(repo, args.engine.resolve(), args.resources.resolve(), raw.resolve())
        state = phase(repo, args.resources, raw)
        print(name, dumped(findings(state)), flush=True)
        states.append(state)
    output(*states, args.out)
    if args.strict:
        verify(*states)


if __name__ == "__main__":
    main()
