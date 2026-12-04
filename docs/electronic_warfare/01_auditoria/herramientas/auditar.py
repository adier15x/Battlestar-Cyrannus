#!/usr/bin/env python3
"""Inventario EW01. Usa el motor oficial para contrastar la reconstrucción."""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import csv
from dataclasses import dataclass, field
import json
import math
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

TOKEN = re.compile(r'`([^`]*)`|"([^"]*)"|([^\x00-\x20]+)')
NUMBER = re.compile(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?')
CAPACITY = ('outfit space', 'weapon capacity', 'engine capacity', 'gun ports', 'turret mounts')
SCAN = ('cargo scan power', 'cargo scan efficiency', 'outfit scan power', 'outfit scan efficiency',
        'asteroid scan power', 'atmosphere scan', 'tactical scan power')
ENERGY = {'energy consumption', 'turning energy', 'afterburner energy', 'fuel energy', 'cooling energy', 'cloaking energy'}
STATUSES = ('discharge', 'corrosion', 'ion', 'scramble', 'leak', 'burn', 'disruption', 'slowing')
EW = (*SCAN, 'cloaking', 'radar jamming', 'optical jamming', *(f'{s} {k}' for s in STATUSES for k in ('protection', 'resistance')))
META = {'category', 'display name', 'plural', 'series', 'index', 'thumbnail', 'description',
        'weapon', 'licenses', 'ammo', 'linked', 'flotsam sprite'}
PAIRS = [
    ('Viper Mk II', 'Raider'), ('Viper Mk VII', 'War Raider'), ('Raptor', 'Heavy Raider'),
    ('Rhino', 'Marauder'), ('Raven', 'Malefactor'), ('Scythe', 'Banshee'), ('Glaive', 'Spectre'),
    ('Maul', 'Wraith'), ('Halberd', 'Liche'), ('Aesir', 'Fenrir'), ('Vanir', 'Hel'),
    ('Jotunn', 'Jormung'), ('Gungnir', 'Nidhogg'), ('Brimir', 'Surtur'),
]
DEADLOCK = {
    'Colonial': 'Manticore Adamant Berzerk Celestra Defender Minotaur Janus Atlas Ranger Heracles Orion Valkyrie Artemis Minerva Jupiter_Mk_I Jupiter_Mk_II Mercury',
    'Cylon': 'Nemesis Hydra Cerastes Gorgon Talon Revenant Arachne Phobos Cerberus Medusa Argos Basestar Guardian_Basestar Cratus Modern_Basestar Vespid',
}
BSGO = {
    'Colonial': 'Viper_Mk_II Viper_Mk_III Viper_Mk_VII Raptor Raptor_FR Rhino Raven Scythe Glaive Maul Halberd Aesir Vanir Jotunn Gungnir Brimir Galactica Pegasus',
    'Cylon': 'Raider Heavy_Raider Heavy_Raider_FR War_Raider Marauder Malefactor Banshee Spectre Wraith Liche Fenrir Hel Jormung Nidhogg Surtur',
}
PRIORITY = {'Raptor', 'Heavy Raider', 'Glaive', 'Spectre', 'Vanir', 'Hel'}


@dataclass
class Node:
    t: list[str]
    site: str
    local: bool
    children: list = field(default_factory=list)
    overwrite: bool = False


def parse(path, root, local):
    roots = []
    stack = [(-1, roots)]
    for line_no, line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(), 1):
        body = line.lstrip(' \t')
        if not body or body.startswith('#'):
            continue
        parts = []
        for token in TOKEN.finditer(body):
            a, b, c = token.groups()
            if c and c.startswith('#'):
                break
            parts.append(a if a is not None else b if b is not None else c)
        if not parts:
            continue
        indent = len(line) - len(body)
        while stack[-1][0] >= indent:
            stack.pop()
        node = Node(parts, f'{path.relative_to(root)}:{line_no}', local)
        stack[-1][1].append(node)
        stack.append((indent, node.children))
    reset = False
    for node in roots:
        if node.t == ['overwrite']:
            reset = True
        else:
            node.overwrite, reset = reset, False
            yield node


def files(root, local):
    return [n for p in sorted((root/'data').rglob('*.txt')) for n in parse(p, root, local)]


def walk(node, ancestry=()):
    for child in node.children:
        yield child, (*ancestry, node)
        yield from walk(child, (*ancestry, node))


def quant(value):
    return int(float(value) * 10000) / 10000


def num(value):
    return float(value) if NUMBER.fullmatch(value) else 0.


def first(node, key, default=''):
    return next((c.t[1] for c in node.children if c.t[0] == key and len(c.t) > 1), default)


def dumped(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def csv_write(out, name, rows, fields=None):
    rows = list(rows)
    fields = fields or list(dict.fromkeys(k for row in rows for k in row))
    with (out/name).open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


@dataclass
class Outfit:
    attrs: dict = field(default_factory=dict)
    meta: dict = field(default_factory=dict)
    licenses: set = field(default_factory=set)
    weapon: dict = field(default_factory=dict)
    special: set = field(default_factory=set)
    sites: list = field(default_factory=list)
    local: bool = False

    def load(self, block):
        for c in block:
            key, *values = c.t
            if key == 'licenses':
                self.licenses.update(values + [n.t[0] for n in c.children])
            elif key == 'weapon':
                self.weapon.update({n.t[0]: n.t[1:] for n in c.children})
            elif key in {'category', 'display name', 'plural', 'thumbnail'} and values:
                self.meta[key] = values[0]
            elif key in {'mass', 'cost'} and values:
                self.meta[key] = num(values[0])
            elif key not in META and values and NUMBER.fullmatch(values[0]) and not key.endswith((' sound', ' effect', ' sprite')):
                self.attrs[key] = quant(values[0])
            elif key not in {'description', 'category', 'display name', 'plural', 'thumbnail', 'series', 'index'}:
                self.special.add(key)

    def use_stats(self):
        return {**self.attrs, 'mass': self.meta.get('mass', 0.), 'cost': self.meta.get('cost', 0.)}


@dataclass
class Ship:
    id: str
    model: str = ''
    base: str = ''
    chassis: Outfit = field(default_factory=Outfit)
    additions: Outfit = field(default_factory=Outfit)
    meta: dict = field(default_factory=dict)
    gear: Counter = field(default_factory=Counter)
    mounts: list = field(default_factory=list)
    bays: list = field(default_factory=list)
    engines: dict = field(default_factory=dict)
    drop_bays: bool = False
    descriptions: list = field(default_factory=list)
    provenance: list = field(default_factory=list)
    blocks: list = field(default_factory=list)
    inherits: dict = field(default_factory=dict)
    exclusions: list = field(default_factory=list)
    effective: dict = field(default_factory=dict)

    def load(self, n, inline=False):
        self.model = n.t[1]
        if len(n.t) > 2 and not inline:
            self.base = self.model
        self.blocks.append(n)
        self.provenance.append(n.site)
        replaced = set()
        for c in n.children:
            key, *values = c.t
            if key == 'attributes':
                self.chassis.load(c.children)
            elif key == 'add' and values == ['attributes']:
                self.additions.load(c.children)
            elif key == 'outfits':
                if key not in replaced:
                    self.gear.clear()
                for child in c.children:
                    amount = int(num(child.t[1])) if len(child.t) > 1 else 1
                    if amount > 0:
                        self.gear[child.t[0]] += amount
                equipped = Counter(w for _, _, w in self.mounts if w)
                if 'armament' not in replaced and equipped - self.gear:
                    self.mounts = [(kind, coords, '') for kind, coords, _ in self.mounts]
            elif key in ('gun', 'turret'):
                if 'armament' not in replaced:
                    self.mounts.clear()
                    replaced.add('armament')
                coords = tuple(map(num, values[:2])) if len(values) >= 2 else (0., 0.)
                weapon = values[2] if len(values) >= 3 else values[0] if len(values) == 1 else ''
                self.mounts.append((key, coords, weapon))
            elif key in ('engine', 'reverse engine', 'steering engine') and len(values) >= 2:
                if 'engines' not in replaced:
                    self.engines.clear()
                    replaced.add('engines')
                self.engines.setdefault(key, []).append(values)
            elif key == 'bay' and len(values) >= 3:
                if key not in replaced:
                    self.bays.clear()
                self.bays.append(values[0])
            elif key == 'remove' and values == ['bays']:
                self.drop_bays = True
            elif key == 'description' and values:
                if key not in replaced:
                    self.descriptions.clear()
                self.descriptions.append(' '.join(values))
            elif key in {'name', 'display name', 'sprite', 'thumbnail', 'plural', 'noun', 'variant map name'} and values:
                self.meta[key] = values[0]
            replaced.add(key)
        if not self.base:
            self.meta.setdefault('display name', self.model)
            self.meta.setdefault('plural', self.meta['display name'] + 's')

    def finish(self, base, outfits):
        if base:
            for key in ('display name', 'plural', 'noun', 'sprite', 'thumbnail'):
                if key not in self.meta and key in base.meta:
                    self.meta[key] = base.meta[key]
                    self.inherits[key] = base.id
            for key in ('gear', 'descriptions'):
                if not getattr(self, key) and getattr(base, key):
                    setattr(self, key, deepcopy(getattr(base, key)))
                    self.inherits[key] = base.id
            for key in ('engine', 'reverse engine', 'steering engine'):
                if key not in self.engines and key in base.engines:
                    self.engines[key] = deepcopy(base.engines[key])
                    self.inherits[key] = base.id
            if not self.chassis.attrs:
                self.chassis = deepcopy(base.chassis)
                self.inherits['attributes'] = base.id
            if not self.bays and not self.drop_bays and base.bays:
                self.bays = list(base.bays)
                self.inherits['bays'] = base.id
            if not self.mounts or not any(any(c) for _, c, _ in self.mounts):
                if not self.mounts and 'gear' in self.inherits:
                    self.mounts = list(base.mounts)
                else:
                    replacement = {k: iter(w for p, _, w in self.mounts if p == k) for k in ('gun', 'turret')}
                    self.mounts = [(p, c, next(replacement[p], '')) for p, c, _ in base.mounts]
                self.inherits['hardpoints'] = base.id
        elif self.drop_bays and not self.base:
            self.bays.clear()
        self.meta.setdefault('thumbnail', self.meta.get('sprite', ''))
        attrs = self.chassis.attrs
        if self.chassis.meta.get('category') == 'Drone' and not attrs.get('automaton'):
            attrs['automaton'] = 1.
        attrs['gun ports'] = sum(p == 'gun' for p, _, _ in self.mounts)
        attrs['turret mounts'] = sum(p == 'turret' for p, _, _ in self.mounts)
        for key, val in self.additions.attrs.items():
            attrs[key] = attrs.get(key, 0.) + val
        for key in ('mass', 'cost'):
            if key in self.additions.meta:
                self.chassis.meta[key] = self.chassis.meta.get(key, 0.) + self.additions.meta[key]
        self.chassis.licenses.update(self.additions.licenses)
        self.effective = self.chassis.use_stats()
        for name, count in self.gear.items():
            if name in outfits:
                for key, value in outfits[name].use_stats().items():
                    self.effective[key] = self.effective.get(key, 0.) + value * count
            else:
                self.exclusions.append(f'outfit ausente: {name}')


def ship_id(t):
    return t[2] if len(t) >= 3 else t[1]


def index(nodes):
    outfits = {}
    ships = {}
    history = defaultdict(list)
    roots = defaultdict(list)
    for node in nodes:
        kind, *args = node.t
        if not args:
            continue
        roots[kind].append(node)
        if kind == 'outfit':
            name = args[0]
            if name not in outfits or node.overwrite:
                outfits[name] = Outfit()
            o = outfits[name]
            o.local |= node.local
            o.sites.append(node.site)
            o.load(node.children)
        if kind == 'ship':
            name = ship_id(node.t)
            history[name].append(node)
            if name not in ships or node.overwrite:
                ships[name] = Ship(name)
            ships[name].load(node)
    return outfits, ships, history, roots


def validate_bases(ships, outfits):
    # UniverseObjects iterates std::map in lexicographic order. Distinguish
    # raw definitions from snapshots already passed through FinishLoading.
    finished = set()
    for name, s in sorted(ships.items()):
        chain = [name]
        base = s.base
        while base:
            if base not in ships:
                s.exclusions.append(f'base ausente: {base}')
                break
            if base in chain:
                s.exclusions.append('ciclo de herencia: ' + ' → '.join([*chain, base]))
                break
            chain.append(base)
            base = ships[base].base
        parent = ships.get(s.base)
        if parent and parent is not s and not s.exclusions and s.base not in finished and parent.base:
            s.exclusions.append(f'base variante sin finalizar al resolver: {s.base}')
        s.finish(parent if parent is not s and not s.exclusions else None, outfits)
        finished.add(name)


def model_family(ship, historical):
    text = f"{ship.id} {ship.model}"
    if 'T-65B' in text:
        return 'T-65B X-Wing', 'Star Wars (denominación)', 'Externa'
    if 'Command Glaive' in text:
        return 'Glaive', 'BSGO (derivada local)', 'Colonial'
    if 'Command Spectre' in text:
        return 'Spectre', 'BSGO (derivada local)', 'Cylon'
    compact = re.sub(r'[^a-z0-9]+', ' ', text.lower())
    compact = re.sub(r'\bmk\b', 'mark', compact)
    options = []
    for (source, faction), families in historical.items():
        for family in families:
            key = family.lower().replace('mk ', 'mark ')
            key = re.sub(r'[^a-z0-9]+', ' ', key)
            if re.search(r'\b'+re.escape(key)+r'\b', compact):
                if faction.lower() in compact or faction == 'Colonial' and key.startswith('viper'):
                    options.append((len(key), family, source, faction))
    if 'cylon' in compact and 'heavy raider' not in compact and re.search(r'\braider\b', compact) and 'war raider' not in compact:
        options.append((6, 'Raider', 'BSGO', 'Cylon'))
    if not options:
        if re.search(r'\bviper\b', compact) and 'mark' not in compact:
            return 'Viper Mk II', 'BSGO (equivalencia inferida)', 'Colonial'
        if 'colonial battlestar' in compact:
            return 'Battlestar genérica', 'BSG (arte acreditado como Pegasus, clase sin confirmar)', 'Colonial'
        for side in ('Colonial', 'Cylon'):
            if side.lower() in compact:
                return ship.model, 'Cyrannus o procedencia no demostrada', side
        return ship.model, 'Cyrannus o procedencia no demostrada', ''
    _, family, source, faction = max(options)
    if family == 'Basestar':
        source = 'BSG (equivalencia Deadlock sin confirmar)'
    if family in {'Defender', 'Valkyrie'}:
        source = 'BSG/Deadlock (identidad nominal compartida)'
    return family, source, faction


def stats(a, gear, outfits):
    get = lambda k: a.get(k, 0.)
    consumption = sum(get(k) for k in ENERGY) + max(get('thrusting energy'), get('reverse thrusting energy'))
    heat = sum(get(k) for k in ('heat generation', 'turning heat', 'afterburner heat', 'fuel heat', 'solar heat', 'cloaking heat'))
    heat += max(get('thrusting heat'), get('reverse thrusting heat')) - get('cooling')
    for scalar in ('hull', 'shield'):
        consumption += get(scalar+' energy') * (1 + get(scalar+' energy multiplier'))
        heat += get(scalar+' heat') * (1 + get(scalar+' heat multiplier'))
    for name, count in gear.items():
        weapon = outfits[name].weapon if name in outfits else {}
        if weapon:
            reload = max(1., num(weapon.get('reload', ['1'])[0]))
            consumption += count * num(weapon.get('firing energy', ['0'])[0]) / reload
            heat += count * num(weapon.get('firing heat', ['0'])[0]) / reload
    mass = get('mass') or 1.
    return {'mass': mass, 'cost': get('cost'), 'shields': get('shields')*(1+get('shield multiplier')),
            'hull': get('hull')*(1+get('hull multiplier')), 'energy capacity': get('energy capacity'),
            'energy generation': 60*(get('energy generation')+get('solar collection')),
            'max energy usage': 60*consumption, 'max heat generation': 60*heat,
            'max heat dissipation': 6*get('heat dissipation')*(get('mass')+get('heat capacity')),
            'speed': 60*get('thrust')/get('drag') if get('drag') else 0,
            'accel': 3600*get('thrust')/mass, 'turn': 60*get('turn')/mass,
            'hull repair': 60*get('hull repair rate')*(1+get('hull repair multiplier')),
            'shield generation': 60*get('shield generation')*(1+get('shield generation multiplier')),
            **{k: get(k) for k in (*CAPACITY,'cargo space','required crew','bunks',*EW)}}


def short_role(s, stats_row, gear, outfits):
    roles = []
    category = s.chassis.meta.get('category','')
    if any(stats_row[k] > 0 for k in SCAN):
        roles.append('reconocimiento/escaneo')
    if any(stats_row[k] > 0 for k in EW if k not in SCAN):
        roles.append('protección electrónica/ocultación declarada')
    if s.bays:
        roles.append('embarque')
    if any('anti-missile' in k.lower() or 'point defense' in k.lower() for k in gear):
        roles.append('defensa puntual')
    if any(outfits[k].weapon.get('ammo') for k in gear if k in outfits):
        roles.append('armamento con munición')
    if category in {'Transport', 'Light Freighter', 'Heavy Freighter', 'Utility', 'Medium Freighter'}:
        roles.append('transporte/utilidad')
    return category + (' / ' + ', '.join(roles) if roles else '')


def envelope(remain, deficit, a, b):
    # Analytical change at the same operating point. Dynamic heat dissipation
    # uses the original engine value plus a mass/attribute scaling, when present.
    return {'coste_delta': b['cost']-a['cost'], 'masa_delta': b['mass']-a['mass'],
            'margen_energia_antes': a['energy generation']-a['max energy usage'],
            'margen_energia_despues': b['energy generation']-b['max energy usage'],
            'margen_termico_antes': a['max heat dissipation']-a['max heat generation'],
            'margen_termico_despues': b['max heat dissipation']-b['max heat generation'],
            'delta_disipacion': b['max heat dissipation']-a['max heat dissipation'],
            'generacion_calor_delta': b['max heat generation']-a['max heat generation'],
            'delta_capacidad_energia': b['energy capacity']-a['energy capacity'],
            'velocidad_antes': a['speed'], 'velocidad_despues': b['speed'],
            'aceleracion_delta': b['accel']-a['accel'], 'giro_delta': b['turn']-a['turn'],
            'espacio_outfit_despues': remain.get('outfit space',0),
            'espacio_arma_despues': remain.get('weapon capacity',0),
            'espacio_motor_despues': remain.get('engine capacity',0),
            'deficits_despues': dumped(deficit)}


def csv_read(path):
    if not path.exists():
        return []
    with path.open(newline='', encoding='utf-8') as stream:
        return list(csv.DictReader(stream))


def native_exports(repo, resources, binary, target):
    with TemporaryDirectory(prefix='ew01-') as temp:
        config = Path(temp)
        for folder in ('plugins', 'saves'):
            (config/folder).mkdir()
        (config/'plugins'/'Battlestar-Cyrannus').symlink_to(repo, target_is_directory=True)
        common = [str(binary), '-r', str(resources), '-c', str(config)]
        for file, flags in {
            'ships': ['--ships', '--loaded', '--variants'],
            'yards': ['--sales', '--ships', '--variants'],
            'outfits': ['--outfits', '--all'],
            'validation': ['--parse-assets'],
        }.items():
            suffix = 'log' if file == 'validation' else 'csv'
            with (target/f'native-{file}.{suffix}').open('w') as output, (target/f'native-{file}.stderr').open('w') as errors:
                return_code = subprocess.run([*common, *flags], stdout=output, stderr=errors, check=False).returncode
            if return_code:
                raise RuntimeError(f'Endless Sky devolvió {return_code} en {file}. Ver {target}.')


def references(nodes, ids):
    fleet_use, mission_use, event_shops = (defaultdict(set) for _ in range(3))
    for n in nodes:
        root, *args = n.t
        context = args[0] if args else ''
        if root == 'fleet':
            faction = first(n, 'government')
            for c in n.children:
                if c.t[0] == 'variant':
                    for member in c.children:
                        if member.t[0] in ids:
                            fleet_use[member.t[0]].add((context, faction, member.site))
        for c, chain in walk(n):
            if not c.local:
                continue
            t = c.t
            p = chain[-1].t[0]
            npc = next((a for a in reversed(chain) if a.t[0] == 'npc'), None)
            if t[0] == 'ship' and len(t) >= 2:
                if root in ('mission','start','person') and t[1] in ids and not (c.children and len(t)==2):
                    faction = first(npc, 'government') if npc else ''
                    mission_use[t[1]].add((context, faction, c.site, p))
            if len(t) >= 3 and t[0] in ('give','take','require') and t[1] == 'ship' and t[2] in ids:
                mission_use[t[2]].add((context, '', c.site, t[0]))
            evt_shop = next((v for v in reversed(chain) if v.t[0] == 'shipyard'), None)
            if root == 'event' and evt_shop and len(evt_shop.t) >= 2 and c is not evt_shop:
                sell_id = t[1] if len(t) >= 2 and t[0] in ('add','remove') else t[0]
                if sell_id in ids:
                    event_shops[sell_id].add((evt_shop.t[1], context, t[0] if t[0] in ('add','remove') else 'directo', c.site))
    # A mission can appear before the fleet it references. Index a second pass
    # over NPC fleet references after all stock fleet memberships are known.
    by_fleet = defaultdict(set)
    for ship, memberships in fleet_use.items():
        for name, _, _ in memberships:
            by_fleet[name].add(ship)
    for n in nodes:
        if n.t[0] != 'mission':
            continue
        for c, chain in walk(n):
            p = chain[-1]
            if c.t[0] == 'fleet' and len(c.t) > 1 and p.t[0] == 'npc':
                if c.children:
                    for variant in c.children:
                        if variant.t[0] == 'variant':
                            for member in variant.children:
                                if member.t[0] in ids:
                                    mission_use[member.t[0]].add((n.t[1], first(p,'government'), member.site, 'flota en línea'))
                else:
                    for ship in by_fleet.get(c.t[1], []):
                        mission_use[ship].add((n.t[1], first(p,'government'), c.site, 'fleet '+c.t[1]))
    return fleet_use, mission_use, event_shops


def evidence_equal(left, right):
    return math.isclose(left, right, rel_tol=1e-5, abs_tol=0.0002)


def compare(name, first_ship, other_ship, kind, rows):
    a, b = (rows.get(first_ship), rows.get(other_ship))
    if not a or not b:
        return dict(familia=name, tipo=kind, lado_a=first_ship or '', lado_b=other_ship or '',
                    estado='Sin contraparte documentada', metricas_a='', metricas_b='', deltas_b_menos_a='',
                    equipo_comun='', equipo_exclusivo_a='', equipo_exclusivo_b='', diagnostico='')
    x, y = a['stats'], b['stats']
    common = a['ship'].gear & b['ship'].gear
    stat_keys = [k for k in x if k in y]
    delta = {k: round(y[k]-x[k],5) for k in stat_keys if not evidence_equal(y[k], x[k])}
    diagnostic = 'Métricas medidas idénticas' if not delta else 'Diferencia medible'
    if set(delta).issubset({'cost'}) and not (a['ship'].gear-b['ship'].gear or b['ship'].gear-a['ship'].gear):
        diagnostic = 'Métricas y equipo equivalentes salvo precio'
    return dict(familia=name,tipo=kind,lado_a=first_ship,lado_b=other_ship,estado='Comparado',
                metricas_a=dumped(x),metricas_b=dumped(y),deltas_b_menos_a=dumped(delta),
                equipo_comun=dumped(common),equipo_exclusivo_a=dumped(a['ship'].gear-b['ship'].gear),
                equipo_exclusivo_b=dumped(b['ship'].gear-a['ship'].gear),diagnostico=diagnostic)


def generate(repo, resources, run, out, facts):
    base_nodes, local = files(resources, False), files(repo, True)
    nodes = base_nodes + local
    outfits, ships, history, roots = index(nodes)
    originals = deepcopy(ships)
    validate_bases(ships, outfits)
    local_ids = {name for name, blocks in history.items() if any(n.local for n in blocks)}
    inline = {}
    for n in local:
        for c, chain in walk(n):
            p = chain[-1].t[0]
            if len(c.t) == 2 and c.t[0] == 'ship' and c.children and p in ('npc', 'person','start'):
                id_ = f'{c.t[1]} [{c.site}]'
                ship = Ship(id_)
                ship.load(c, inline=True)
                originals[id_] = deepcopy(ship)
                # NPC::Load and ShipFactory instantiate inline definitions after
                # stock loading. A two-token node only inherits display metadata.
                model = ships.get(ship.model)
                if model:
                    for key in ('display name','plural','noun','thumbnail'):
                        if key in model.meta and not first(c,key):
                            ship.meta[key] = model.meta[key]
                ship.finish(None, outfits)
                inline[id_] = (ship, n.t[1] if len(n.t)>1 else n.t[0], first(chain[-1],'government'))
    native_stats = {r['model']: r for r in csv_read(run/'native-ships.csv')}
    native_gear = {r['name']: r for r in csv_read(run/'native-outfits.csv')}
    native_yard = defaultdict(set)
    with (run/'native-yards.csv').open(encoding='utf-8',newline='') as f:
        for record in list(csv.reader(f))[1:]:
            if len(record) < 2:
                continue
            for name in next(csv.reader([','.join(record[1:])], delimiter=';')):
                if name:
                    native_yard[name].add(record[0])
    fle, mis, event = references(nodes, local_ids)
    installed = Counter(name for id_ in local_ids for name in ships[id_].gear)
    historical = {(key,side): [f.replace('_',' ') for f in names.split()]
                  for key, matchup in [('BSGO',BSGO),('Deadlock',DEADLOCK)] for side,names in matchup.items()}
    historic = {(h['juego'], h['familia'], h['variante']):h for h in csv_read(facts/'naves_historicas.csv')}
    counters = Counter()
    contradictions, inventory, effective, redundancies, dependencies = [], [], [], [], []
    groups, report_rows, stock_variants = defaultdict(list), {}, defaultdict(list)
    ship_tree = {**{k: ships[k] for k in sorted(local_ids)}, **{k:v[0] for k,v in sorted(inline.items())}}
    tracked_comparison = ('cost','mass','shields','hull','energy capacity','energy generation','max energy usage',
                          'max heat generation','max heat dissipation','speed','accel','turn','cargo space','required crew','bunks')
    def finding(id_, cat, original, current, problem, impact, solution, confidence='Alta'):
        s = ship_tree[id_]
        contradictions.append(dict(id=f'EW01-{len(contradictions)+1:03}',nave=id_,fuente=' | '.join(s.provenance),
                                   original=original,actual=current,evidencia=problem,gravedad=cat,
                                   consecuencias=impact,solucion=solution,dependencias='Motor 0.11.4 / datos fijados',
                                   confianza=confidence))
    for id_, s in ship_tree.items():
        declared = originals[id_]
        family, source, faction = model_family(s,historical)
        fleet = sorted(fle[id_])
        missions = sorted(mis[id_])
        if id_ in inline:
            missions = [(inline[id_][1], inline[id_][2], s.provenance[0], 'definición en línea')]
        affiliations = sorted({row[1] for row in fleet+missions if row[1]})
        faction = faction or (' | '.join(affiliations) if affiliations else 'Sin asignación demostrable')
        groups[family].append(id_)
        n = native_stats.get(id_)
        a = stats(s.effective,s.gear,outfits)
        if n:
            a['idle/max heat'] = num(n['idle/max heat'])
        role = short_role(s,a,s.gear,outfits)
        divergences = {k:[a[k],num(n[k])] for k in tracked_comparison
                       if n and not evidence_equal(a[k], num(n[k]))}
        if n:
            for key in ('outfit space','weapon capacity','engine capacity'):
                reconstructed = s.chassis.attrs.get(key,0.)
                if not evidence_equal(reconstructed,num(n[key])):
                    divergences['casco '+key]=[reconstructed,num(n[key])]
            if s.effective.get('fuel capacity',0.) != num(n['fuel']):
                divergences['fuel capacity']=[s.effective.get('fuel capacity',0.),num(n['fuel'])]
            for mask, k in [('gun ports','gun mounts'),('turret mounts','turret mounts')]:
                if s.chassis.attrs[mask] != num(n[k]):
                    divergences[mask] = [s.chassis.attrs[mask],num(n[k])]
        status = 'No resoluble' if s.exclusions else 'En línea, sin exportación nativa' if id_ in inline else 'Reconciliar' if divergences or not n else 'Verificada'
        counters[status] += 1
        standard = historic.get(('BSGO',family,'Estándar')) or historic.get(('Deadlock',family,'Estándar')) or {}
        role_old = standard.get('rol','')
        evidence = standard.get('fuente','')
        desc = '\n'.join(s.descriptions)
        mounts = dict(Counter(k for k, _, _ in s.mounts))
        record = dict(id=id_,nombre_visible=s.meta.get('display name',s.model),nombre_instancia=s.meta.get('name',''),
                      definiciones=' | '.join(s.provenance),lineas_complemento=' | '.join(b.site for b in declared.blocks if b.local),
                      cantidad_definiciones=sum(b.local for b in declared.blocks),
                      tipo='NPC/instancia en línea' if id_ in inline else ('Variante del motor' if s.base else 'Modelo raíz'),
                      faccion=faction,familia=family,procedencia=source,nave_base=s.base,categoria=s.chassis.meta.get('category',''),
                      especializacion_original=role_old,fuente_historica=evidence,especializacion_actual=role,descripcion=desc,
                      atributos_declarados=dumped(declared.chassis.use_stats()),adiciones_declaradas=dumped(declared.additions.use_stats()),
                      herencia=dumped(s.inherits),equipo_declarado=dumped(declared.gear),equipo_efectivo=dumped(s.gear),
                      disponibilidad_inicial=' | '.join(sorted(native_yard[id_])),
                      disponibilidad_dinamica=dumped(sorted(event[id_])),
                      licencias=dumped(sorted(s.chassis.licenses)),flotas=dumped(fleet),misiones_y_otras_referencias=dumped(missions),
                      sprite=s.meta.get('sprite',''),miniatura=s.meta.get('thumbnail',''),estado=status)
        inventory.append(record)
        effective.append(dict(id=id_,estado=status,nave_base=s.base,herencia=dumped(s.inherits),
                              atributos_casco=dumped(s.chassis.use_stats()),atributos_efectivos=dumped(s.effective),
                              equipo=dumped(s.gear),monturas=dumped(mounts),armamento_declarado_en_monturas=dumped(s.mounts),
                              bahias=dumped(Counter(s.bays)),puntos_motores=dumped(s.engines),
                              divergencias=dumped(divergences),exclusiones=dumped(s.exclusions),**a))
        report_rows[id_] = {'ship':s,'stats':a,'record':record}
        if s.base:
            dependencies.append(dict(tipo='Base naval',objeto=id_,destino=s.base,fuente=s.provenance[-1],
                                     estado=' | '.join(s.exclusions) or 'Resuelta',detalle=dumped(s.inherits)))
        if len(declared.blocks) > 1:
            terrain = {b.t[1] for b in declared.blocks}
            dependencies.append(dict(tipo='Redefinición naval',objeto=id_,destino=s.model,fuente=' | '.join(s.provenance),
                                     estado='Conflicto de identidad' if len(terrain)>1 else 'Acumulativa',
                                     detalle=dumped([{'origen':b.site,'overwrite':b.overwrite,'bloques':[c.t[0] for c in b.children]} for b in declared.blocks])))
            if len(terrain)>1:
                finding(id_,'Alta',str(sorted(terrain)),s.model,'Identificador con distintos modelos base',
                        'La última definición puede cambiar la familia.', 'Confirmar intención y resolver la colisión.')
        if status == 'No resoluble':
            finding(id_,'Alta','Dependencias válidas',str(s.exclusions),'Referencia faltante/circular',
                    'La configuración puede quedar incompleta.', 'Revisar la referencia y su orden.')
        elif status == 'Reconciliar':
            finding(id_,'Informativa','Exportación del motor',dumped(divergences),'Contraste incompleto o divergente',
                    'Limita la confianza del cálculo, sin demostrar un error jugable.', 'Resolver causa reproducible.')
        for outf in (o for o in s.gear if o in outfits and outfits[o].weapon):
            if s.gear[outf] and not outfits[outf].weapon.get('ammo'):
                continue
            ammo = outfits[outf].weapon.get('ammo', [''])[0]
            if ammo and not s.gear.get(ammo):
                finding(id_,'Media','Armamento stock con munición',f'{outf} exige {ammo}',
                        'El arma está instalada y no consta una unidad de su munición.',
                        'El arma requiere abastecimiento antes del uso.', 'Comprobar si la venta vacía está prevista.')
        for cap in CAPACITY:
            if s.effective.get(cap,0.) < -.001:
                finding(id_,'Media',f'{cap} ≥ 0',str(round(s.effective[cap],4)),
                        'Configuración stock por debajo del mínimo de instalación',
                        'Puede limitar la personalización o exigir quitar equipo.',
                        'Revisar capacidad y carga de fábrica en una etapa de balance.')
        if family in PRIORITY and role_old and not any(a[k]>0 for k in SCAN) and not any(a[k]>0 for k in EW if k not in SCAN):
            finding(id_,'Media',role_old,'Sin escaneo ni protección electrónica positiva en los atributos auditados',
                    f'Estadísticas históricas {evidence} / equipo {dumped(s.gear)}',
                    'Este stock no materializa por equipo la faceta informática.',
                    'Probar un módulo pasivo de rol con un presupuesto separado.', 'Media')
        for name, copies in sorted(s.gear.items()):
            equipment = outfits.get(name)
            if not equipment:
                redundancies.append(dict(nave=id_,outfit=name,instaladas=copies,retiradas=0,clase='Incompatible',
                                         evidencia='Referencia no definida'))
                continue
            if not equipment.local:
                dependencies.append(dict(tipo='Outfit original instalado',objeto=id_,destino=name,fuente=equipment.sites[-1],
                                         estado='Definido',detalle=str(copies)))
            gear = s.gear.copy()
            gear[name] -= 1
            remain = s.effective.copy()
            for key, value in equipment.use_stats().items():
                remain[key] = remain.get(key,0.)-value
            deficit = {k:round(remain[k],4) for k in CAPACITY if remain.get(k,0.) < -.001 and remain[k] < s.effective.get(k,0.)-.001}
            before, after = stats(s.effective,s.gear,outfits), stats(remain,gear,outfits)
            beneficial = {k:v for k,v in equipment.attrs.items() if v>0 and not k.endswith((' energy',' heat'))}
            ammo_consumers = [w for w,c in s.gear.items() if c and w in outfits and outfits[w].weapon.get('ammo',[''])[0] == name]
            declared_weapon_users = [w for w,o in outfits.items() if o.weapon.get('ammo',[''])[0] == name]
            declared_ammo_container = 'ammo' in equipment.special or bool(declared_weapon_users)
            inert = not equipment.weapon and not equipment.special and not equipment.licenses and not equipment.attrs and not declared_ammo_container
            if deficit or (not remain.get('thrust',0) and s.effective.get('thrust',0)) or (not remain.get('turn',0) and s.effective.get('turn',0)) or (not remain.get('energy capacity',0) and s.effective.get('energy capacity',0)):
                label = 'Esencial'
                reason = 'La retirada agrava un límite o deja la nave sin giro, empuje o reserva energética.'
            elif inert:
                label = 'Redundante confirmado'
                reason = 'Sin atributos ni arma, vínculos, licencia o papel como munición. Solo cambia coste/masa, si están declarados.'
            elif set(equipment.attrs).issubset({'outfit space','cooling','heat dissipation'}) and equipment.attrs.get('cooling',0)>0 and after['max heat dissipation']>after['max heat generation'] and after['energy generation']>=after['max energy usage']:
                label = 'Potencialmente redundante'
                reason = 'La retirada conserva márgenes positivos en la envolvente estática. Falta prueba de calor externo, picos y averías.'
            elif declared_ammo_container and not ammo_consumers and not equipment.weapon and not beneficial:
                label = 'Potencialmente redundante'
                reason = 'No consta lanzador consumidor en stock. Una reconfiguración puede utilizarlo.'
            elif any(equipment.attrs.get(k,0)>0 for k in EW) or any(s1 in name.lower() for s1 in ('computer','scanner','radar','jammer')):
                label = 'Especializado'
                reason = 'Aporta escaneo, protección u otra función técnica declarada.'
            elif any(equipment.attrs.get(k,0)>0 for k in ('thrust','turn','energy generation','energy capacity','cooling','hyperdrive','hull repair rate','shield generation')) and installed[name]>1:
                label = 'Compartido justificadamente'
                reason = 'La retirada cambia una capacidad verificable de un subsistema compartido.'
            elif equipment.weapon or beneficial or ammo_consumers:
                label = 'Complementario'
                reason = 'Contribución funcional o munición utilizada en la configuración inicial.'
            else:
                label = 'Pendiente de evaluación'
                reason = 'El modelo numérico no determina su función efectiva.'
            counters['equipamientos '+label] += 1
            ref = native_gear.get(name,{})
            diff_gear = {key:[v,num(ref[key])] for key,v in equipment.use_stats().items()
                         if key in ref and not evidence_equal(v,num(ref[key]))}
            redundancies.append(dict(nave=id_,outfit=name,fuente_outfit=' | '.join(equipment.sites),
                                     origen='Cyrannus' if equipment.local else 'Endless Sky',
                                     instaladas=copies,retiradas=1,clase=label,evidencia=reason,consumidores_municion=dumped(ammo_consumers),
                                     modelo='Contrafactual estático, sin disparar, comerciar ni transferir equipo en el juego',
                                     delta_atributos=dumped({k:-v for k,v in equipment.use_stats().items() if v}),
                                     divergencias_outfit_motor=dumped(diff_gear),
                                     **envelope(remain,deficit,before,after)))
        if 'Advanced' in id_ and not any(t in id_ for t in ('(Artillery)',' Patrol','Trial','Flight','Embarcado')):
            stock_variants[family].append(id_)

    deadlock_checks = [
        ('Colonial Orion','Ocultación ECM en Deadlock','Cloaking 0 con dos escáneres instalados',
         lambda a: not a['cloaking'], 'El reconocimiento no incluye salida furtiva de fábrica.',
         'Evaluar ocultación con costes y sin regalarla a toda la clase.'),
        ('Colonial Manticore','Corbeta de reconocimiento con DRADIS de largo alcance','Potencias de escaneo 0',
         lambda a: not any(a[k]>0 for k in SCAN), 'La exploración no se distingue por escaneo stock.',
         'Probar una especialización de reconocimiento ligera.'),
        ('Cylon Nemesis Corvette','Corbeta tecnológica ligera con hackeo','Sin escáner ni protección electrónica en las métricas',
         lambda a: not any(a[k]>0 for k in EW), 'El equivalente local se orienta a fuego convencional en vez de inspección técnica.',
         'Comparar un escáner o estado ficticio con la carga convencional.'),
        ('Colonial Celestra','Ablación defensiva remota en Deadlock','Dos bahías y reparación de embarcadas',
         lambda a: True, 'El soporte local está dirigido a las naves atracadas en vez de blindar aliados externos.',
         'Mantener mantenimiento de embarcadas y documentar la adaptación de rol.'),
        ('Cylon Hydra','Reparación del casco de un aliado a distancia en Deadlock','Dos bahías y reparación de embarcadas',
         lambda a: True, 'La reparación de aliados requiere que sean embarcados en esta adaptación.',
         'Medir tiempos de reparación y distinguir la logística de la Celestra.'),
    ]
    for ship, original, current, predicate, impact, solution in deadlock_checks:
        if ship in report_rows and predicate(report_rows[ship]['stats']):
            data = report_rows[ship]
            family = data['record']['familia']
            evidence = historic.get(('Deadlock',family,'Estándar'),{}).get('fuente','')
            finding(ship,'Media',original,current,f'{evidence} / equipo {dumped(data["ship"].gear)}',
                    impact,solution,'Media')
    preferred = {'Viper Mk II':'Colonial Viper','Viper Mk III':'Colonial Viper Mk III',
                 'Viper Mk VII':'Colonial Viper Mk VII','Raven':'Colonial Raven','Raptor FR':'Colonial Raptor FR',
                 'Heavy Raider FR':'Cylon Heavy Raider FR'}
    ids = {}
    for (_,side), families in historical.items():
        for fam in families:
            exact = preferred.get(fam, f'{side} {fam}')
            if exact in report_rows:
                ids[fam] = exact
            elif fam in {'Viper Mk II','Viper Mk III','Viper Mk VII'}:
                ids[fam] = next((k for k in groups[fam] if k in {fam, fam.replace('Mk','Mark')}), '')
    comparisons = []
    for x,y in PAIRS:
        record = compare(f'{x} / {y}', ids.get(x), ids.get(y), 'Contraparte',report_rows)
        comparisons.append(record)
        if record['diagnostico'].startswith(('Métricas medidas idénticas','Métricas y equipo equivalentes')):
            a, b = record['lado_a'], record['lado_b']
            sa, sb = report_rows[a], report_rows[b]
            if sa['ship'].gear == sb['ship'].gear:
                finding(a,'Baja',f'Contrapartes {x}/{y}',f'Métricas auditadas y equipo iguales a {b}',
                        'Simetría funcional en las variables examinadas',
                        'Decisión de facción sin diferencia en estas variables.', 'Confirmar simetría deseada o diferenciar por rol.','Media')
            else:
                finding(a,'Informativa',f'Contrapartes {x}/{y}',f'Métricas medidas iguales entre {a} y {b}',
                        'El equipo tiene referencias diferentes. El análisis agregado no iguala daños, animaciones ni IA.',
                        'Con las variables examinadas no se distingue el rendimiento general de las facciones.',
                        'Medir diferencias de armas y preservar la simetría cuando sea intencionada.','Alta')
    for (game,side), fams in historical.items():
        if game != 'BSGO': continue
        for fam in fams:
            variants = stock_variants[fam] or ['']
            for variant in variants:
                baseline = ids.get(fam)
                if variant.endswith('(Advanced, Artillery)'):
                    counterpart = variant.replace('(Advanced, Artillery)','(Artillery)')
                    if counterpart in report_rows:
                        baseline = counterpart
                if variant.endswith('(Advanced Hangar)'):
                    hull = variant.removesuffix(' (Advanced Hangar)')
                    baseline = next((name for name in (hull+' (Hangar)',hull) if name in report_rows),baseline)
                comparisons.append(compare(fam,baseline,variant,'Estándar/avanzada',report_rows))
    for family in sorted(PRIORITY):
        for id_ in groups[family]:
            if id_ != ids.get(family) and id_ not in stock_variants[family]:
                comparisons.append(compare(family,ids.get(family),id_,'Mando: otras configuraciones',report_rows))
    family_rows = []
    for key, row in historic.items():
        game, family, variant = key
        mapped = groups[family] if variant == 'Estándar' else stock_variants[family]
        identified = [k for k in mapped if k in report_rows]
        if game == 'Deadlock':
            identified = [k for k in identified if report_rows[k]['record']['procedencia'].startswith(('Deadlock', 'BSG/Deadlock', 'BSG (equiv'))]
        family_rows.append({**row, 'presencia_cyrannus': 'Sí' if identified else 'No identificada',
                            'definiciones_cyrannus': ' | '.join(identified)})
    for family in sorted(groups):
        if not any(h[1] == family for h in historic):
            family_rows.append(dict(juego='Cyrannus/otro',familia=family,variante='Estándar',
                                    rol='',fuente='',confianza='Procedencia histórica no atribuida',
                                    presencia_cyrannus='Sí',definiciones_cyrannus=' | '.join(groups[family])))
    for id_, record in report_rows.items():
        if record['ship'].base:
            comparisons.append(compare(record['record']['familia'],record['ship'].base,id_,'Variante explícita',report_rows))
    for row in comparisons:
        if row['tipo'] == 'Estándar/avanzada':
            std = historic.get(('BSGO',row['familia'],'Estándar'),{})
            adv = historic.get(('BSGO',row['familia'],'Avanzada'),{})
            row['historia_a'] = std.get('fuente','')
            row['historia_b'] = adv.get('fuente','')
            row['cambios_historicos_documentados'] = dumped({
                key:[std[key],adv[key]] for key in ('clasificacion','rol','armas','fuselaje','motores','computadoras',
                'energia','regeneracion_energia','estructura','blindaje','velocidad','giro','dradis','firewall','emisor')
                if std.get(key) and adv.get(key) and std[key] != adv[key]
            })
    csv_write(out,'inventario_naval.csv',inventory)
    csv_write(out,'configuraciones_efectivas.csv',effective)
    csv_write(out,'equipamientos_redundantes.csv',redundancies)
    csv_write(out,'contradicciones_navales.csv',contradictions,
              ['id','nave','fuente','original','actual','evidencia','gravedad','consecuencias','solucion','dependencias','confianza'])
    csv_write(out,'comparacion_variantes.csv',comparisons)
    csv_write(out,'clasificacion_historica.csv',family_rows)
    csv_write(out,'dependencias_y_redefiniciones.csv',dependencies)
    csv_write(out,'censo_archivos.csv',[dict(archivo=path,**{kind:n for kind,n in types.items()})
                                      for path,types in sorted(file_census(local).items())])
    summary = dict(definiciones_raiz=sum(n.t[0]=='ship' for n in local),id_stock=len(local_ids),en_linea=len(inline),
                   inventariadas=len(inventory),con_herencia=sum(bool(s.inherits) for s in ship_tree.values()),
                   con_base=sum(bool(s.base) for s in ship_tree.values()),familias=len(groups),
                   catalogo_historico=len(historic),contradicciones=len(contradictions),
                   pares_nativos_verificados=counters['Verificada'],contadores=dict(counters),
                   grupos_raiz=dict(Counter(n.t[0] for n in local)),
                   especializadas_mando=[{**report_rows[x]['record'],'metricas':report_rows[x]['stats']}
                                         for fam in sorted(PRIORITY) for x in groups[fam]],
                   variantes_evaluadas=sum(c['estado']=='Comparado' for c in comparisons))
    csv_write(out,'evaluacion_familias.csv',assess(groups,report_rows,historic,comparisons,redundancies))
    (out/'resumen.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    return counters


def assess(groups, ships, history, comparisons, components):
    review = {group: [] for group in groups}
    for row in components:
        review[ships[row['nave']]['record']['familia']].append(row['clase'])
    no = 'No evaluable'
    for family, names in sorted(groups.items()):
        records = [ships[n]['record'] for n in names]
        reference = history.get(('BSGO',family,'Estándar')) or history.get(('Deadlock',family,'Estándar')) or {}
        mapped = [ships[n] for n in names if ships[n]['record']['estado']=='Verificada']
        baseline = next((m for m in mapped if '(Advanced' not in m['ship'].id and '(' not in m['ship'].id),None)
        gear = Counter(review[family])
        conflicts = gear['Incompatible'] + gear['Redundante confirmado']
        stock_checked = len(mapped)
        tech = round(10*stock_checked/len(names),1) if stock_checked else no
        efficiency = round(10*(1-conflicts/sum(gear.values())),1) if gear and not gear['Pendiente de evaluación'] else no
        role = reference.get('rol','')
        fidelity = identity = narrative = function = differentiation = coherence = no
        just = {'compatibilidad':f'{stock_checked}/{len(names)} contrastes de stock concordantes; escritorio 0.11.4.',
                'eficiencia':f'{dict(gear)}. Índice de incompatibilidad o redundancia demostrada, sin certificar balance.'}
        if baseline and family in PRIORITY and role:
            base_stats=baseline['stats']
            categories = [
                any(base_stats[k]>0 for k in SCAN),
                any(base_stats[k]>0 for k in EW if k not in SCAN),
            ]
            function = round(10*sum(categories)/len(categories),1)
            fidelity = round(10*(1+sum(categories))/3,1)
            identity = function
            just.update(fidelidad='1 punto de equivalencia nominal más 1 por cada faceta de reconocimiento o protección verificada, sobre 3.',
                        identidad='Facetas de reconocimiento y protección materializadas en el stock base.',
                        especializacion=f'{categories}, fuente {reference.get("fuente","")}. No incluye auras ni hackeo.')
            desc = baseline['record']['descripcion'].lower()
            if any(term in desc for term in ('escan','reconoc','interferencia','electron')):
                narrative = (10 if any(categories) else 0)
                just['descripcion']='Contraste de la mención de escaneo/reconocimiento/EW con las facetas medidas.'
        pairs = [c for c in comparisons if c['tipo']=='Contraparte' and c['estado']=='Comparado' and family in c['familia'].split(' / ')]
        if pairs:
            c=pairs[0]
            deltas=json.loads(c['deltas_b_menos_a'])
            buckets=[{'speed','accel','turn'},{'mass','shields','hull'},{'energy capacity','energy generation','max energy usage'},set(EW)]
            unequal=sum(bool(b.intersection(deltas)) for b in buckets)
            differentiation = 2.5*unequal
            just['diferenciacion']=f'{unequal}/4 ejes con diferencias (movilidad, defensa, energía, EW), {c["lado_a"]} y {c["lado_b"]}.'
        upgrades=[c for c in comparisons if c['tipo']=='Estándar/avanzada' and c['familia']==family and c['estado']=='Comparado']
        if upgrades and family in PRIORITY:
            count=sum(bool(set(EW).intersection(json.loads(c['deltas_b_menos_a']))) for c in upgrades)
            coherence=round(10*count/len(upgrades),1)
            just['variantes']=f'{count}/{len(upgrades)} variantes avanzadas cambian al menos un atributo de reconocimiento/protección. Mide foco EW.'
        yield dict(familia=family,definiciones=len(names),ids=' | '.join(names),fidelidad_historica=fidelity,identidad=identity,
                   coherencia_descriptiva=narrative,especializacion_funcional=function,diferenciacion=differentiation,
                   coherencia_variantes=coherence,eficiencia_equipamientos=efficiency,compatibilidad_tecnica=tech,
                   justificacion=dumped(just),datos_pendientes='No evaluable indica que la rúbrica carece de evidencia funcional de esta familia.')



def file_census(nodes):
    out = defaultdict(Counter)
    for n in nodes:
        out[n.site.rsplit(':',1)[0]][n.t[0]] += 1
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo',type=Path)
    parser.add_argument('--resources',type=Path,required=True)
    parser.add_argument('--native-dir',type=Path,required=True)
    parser.add_argument('--engine',type=Path)
    parser.add_argument('--facts',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--out',type=Path,default=Path(__file__).resolve().parents[1])
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    args.native_dir.mkdir(parents=True,exist_ok=True)
    if args.engine:
        native_exports(args.repo.resolve(),args.resources.resolve(),args.engine.absolute(),args.native_dir.resolve())
    print(dict(generate(args.repo.resolve(),args.resources.resolve(),args.native_dir,args.out,args.facts)))


if __name__ == '__main__':
    main()
