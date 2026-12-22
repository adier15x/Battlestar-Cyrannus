"""Inventaría las rutas originales y construye el cambio visual desde la base."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import re
import runpy
import unicodedata

from PIL import Image, PngImagePlugin
from torretas.vuelo3d import MODELOS, fotogramas
from torretas.octava.piezas import CARABINA, TORRE, SIZE as UNDERTOW_SIZE

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
AUDIT = runpy.run_path(str(REPO/'docs/electronic_warfare/01_auditoria/herramientas/auditar.py'))
NAMESPACES = {
    'thumbnail': 'outfit/cyrannus_arsenal', 'hardpoint sprite': 'hardpoint/cyrannus',
    'sprite': 'projectile/cyrannus', 'icon': 'icon/cyrannus', 'effect': 'effect/cyrannus',
}
DOCUMENTED = {
    'outfit/cyrannus_ew/colonial_pulse_projector':
        'docs/electronic_warfare/02_implementacion/CREDITOS_GRAFICOS.md',
    'outfit/cyrannus_ew/cylon_phase_emitter':
        'docs/electronic_warfare/02_implementacion/CREDITOS_GRAFICOS.md',
    'outfit/cyrannus_expansion/industrial_remos': 'docs/outfits_expansion/CREDITOS_GRAFICOS.md',
}
AMMO = {'Concussion Missile', 'Concussion Missile Storage Rack', 'Proton Torpedo'}
GENERIC = {'hardpoint/ballistic', 'hardpoint/javelin turret'}
SUFFIX = re.compile(r'([=+\-^~]\d*|)(@sw)?(@[12]x)?$')
WORD = re.compile(r'"[^"]*"|`[^`]*`|[^\s]+')
CLONES = Path('data/arsenal_propio_efectos.txt')


def slug(text):
    ascii_text = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '_', ascii_text.lower()).strip('_')


def first(block, key):
    return next((c.t[1] for c in block.children if c.t[0] == key and len(c.t) >= 2), '')


def line_site(node):
    path, line = node.site.rsplit(':', 1)
    return Path(path), int(line)-1


def replace_token(line, index, expected, value):
    token = list(WORD.finditer(line))[index]
    actual = token.group()
    if actual.strip('"`') != expected:
        raise ValueError(f'{expected!r} ≠ {actual!r} en {line!r}')
    quoted = f'"{value}"'
    return line[:token.start()] + quoted + line[token.end():]


class Resources:
    def __init__(self, game, base):
        self.lookup = defaultdict(dict)
        for kind, root in [('juego base', game), ('complemento', base)]:
            for path in sorted((root/'images').rglob('*')):
                if path.suffix.lower() not in {'.png', '.jpg', '.jpeg', '.webp'}:
                    continue
                relative = path.relative_to(root/'images')
                suffix = SUFFIX.search(relative.stem)
                if suffix.group(2):
                    continue
                stem = relative.stem[:suffix.start()]
                frame = re.search(r'\d+$', suffix.group(1))
                key = (bool(suffix.group(3) == '@2x'), int(frame[0]) if frame else 0)
                self.lookup[str(relative.parent/stem)][key] = (kind, path, suffix[0])

    def get(self, route):
        return self.lookup[route]

    def frames(self, route):
        windows = []
        for (retina, frame), (_, path, suffix) in sorted(self.get(route).items()):
            with Image.open(path) as img:
                windows.append({'retina': retina, 'index': frame, 'suffix': suffix,
                                'size': img.size, 'bounds': img.convert('RGBA').getbbox()})
        if not windows:
            raise ValueError(f'Ruta sin recurso efectivo {route}')
        return windows

    def origin(self, route):
        if route in DOCUMENTED:
            return 'propio documentado', DOCUMENTED[route]
        entries = self.get(route)
        if entries and all(x[0] == 'juego base' for x in entries.values()):
            return 'juego base', f'Endless Sky 0.11.4/images/{route}'
        if route.startswith(('projectile/bc_col_', 'projectile/bc_cyl_',
                             'projectile/bsg_col_', 'projectile/bsg_cyl_')):
            if any(s in route for s in ('laser', 'cannon', 'round')):
                return 'origen incierto', 'Archivo local. Sin crédito que acredite esta ruta'
            return 'juego base', 'Derivado local documentado en MISILES-creditos.txt'
        return 'origen incierto', 'Archivo local. Sin crédito que acredite esta ruta'


def manufacture(name, weapon, source):
    lower = name.lower()
    main = re.sub(r' \((?:Shield|Hull)\)$', '', name)
    premium = '-P ' in main
    main = main.replace('-P ', ' ')
    shot = first(weapon, 'sprite') if weapon else ''
    mount = first(weapon, 'hardpoint sprite') if weapon else ''
    if 'industrial' in lower or name.startswith(('Undertow',)):
        faction = 'Industrial'
    elif 'cylon' in lower or 'cylon' in shot or 'bc_cyl_' in shot:
        faction = 'Cylon'
    elif 'colonial' in lower or 'colonial' in shot or 'bc_col_' in shot:
        faction = 'Colonial'
    elif name == 'Concussion Missile Storage Rack' or name == 'Concussion Missile':
        faction = 'Cylon'
    elif name == 'Proton Torpedo' or name.startswith('BC col Mining'):
        faction = 'Colonial'
    else:
        faction = 'Independiente'
    if name == CARABINA:
        kind = 'boarding'
    elif not weapon:
        kind = 'magazine' if 'magazine' in lower or 'storage rack' in lower else 'warhead'
    elif 'ballistic' in source:
        kind = 'ballistic'
    elif first(weapon, 'ammo'):
        kind = 'missile'
    elif 'mining' in lower:
        kind = 'mining'
        faction = 'Colonial' if 'bc col ' in lower else 'Cylon'
    elif 'remos' in lower:
        kind = 'tractor'
    elif 'ion bolt' in shot:
        kind = 'ion'
    else:
        kind = 'beam'
    offsets = next((c.t[1:] for c in weapon.children if c.t[0] == 'hardpoint offset'), []) if weapon else []
    offset = tuple(float(n)*2 for n in offsets)
    offset = (0, *offset) if len(offset) == 1 else offset or (0, 0)
    # La geometría y la copia a 1x usan la misma posición lógica de boca.
    mouth = (.15 if offset[0] else 0, .85 if offset[1] else 0)
    return {'id': name, 'faction': faction, 'kind': kind, 'chassis': main, 'premium': premium,
            'warhead': 'shield' if 'shield' in lower else 'hull' if 'hull' in lower else '',
            'fixed': not mount, 'offset': offset, 'mouth': mouth,
            'heavy': any(x in lower for x in ('heavy', ' xl', 'nuclear', 'deluge', 'pegasus', 'basestar')),
            'source': source}


class Plan:
    def __init__(self, base, game):
        self.base = base
        self.game = game
        self.res = Resources(game, base)
        self.jobs = {}
        self.edits = defaultdict(dict)
        self.insertions = defaultdict(dict)
        self.clones = {}
        self.inventory = []
        self.audio = []
        self.submunitions = []
        self.outfits = {}
        self.sources = {}
        self.history = defaultdict(list)
        self.local_effects = set()
        self.effects = {}
        self.historical = defaultdict(list)
        for archive in ('visual_equipment_mapping.txt', 'Visual_Equipment_02_sources.txt'):
            for line in (base/archive).read_text(encoding='utf-8-sig').splitlines():
                fields = [part.strip() for part in line.split('|')]
                if len(fields) >= 3:
                    self.historical[fields[0]].append(f'{archive} → {fields[-1]}')
        self.nodes = AUDIT['files'](game, False) + AUDIT['files'](base, True)
        for root in self.nodes:
            if len(root.t) < 2:
                continue
            key, name = root.t[:2]
            if key == 'effect':
                self.effects[name] = root
                if root.local:
                    self.local_effects.add(name)
            if key == 'outfit':
                self.history[name].append(root)
                state = self.outfits.setdefault(name, {'root': {}, 'weapon': {}})
                if root.overwrite:
                    state['root'].clear()
                    state['weapon'].clear()
                for child in root.children:
                    field = child.t[0]
                    if field == 'weapon':
                        for nested in child.children:
                            # Weapon::LoadWeapon accumulates repeated effect and submunition entries.
                            if nested.t[0].endswith(' effect') or nested.t[0] == 'submunition':
                                state['weapon'].setdefault(nested.t[0], []).append(nested)
                            else:
                                state['weapon'][nested.t[0]] = [nested]
                    else:
                        state['root'][field] = [child]
                if root.local:
                    self.sources[name] = root.site.split(':', 1)[0]

    def edit(self, node, destination):
        if not node.local:
            raise ValueError(f'Intento de modificar una definición heredada: {node.site}')
        path, line = line_site(node)
        value = (node.t[0], node.t[1], destination)
        if line in self.edits[path] and self.edits[path][line] != value:
            raise ValueError(f'Rutas incompatibles para {node.site}')
        self.edits[path][line] = value

    def record(self, spec, node, kind, old, new, status, note=''):
        origin, evidence = self.res.origin(old) if old else ('sin imagen previa', node.site)
        self.inventory.append({
            'id': spec['id'], 'faccion': spec['faction'], 'familia': spec['kind'],
            'variante': spec['warhead'] or ('-P' if spec['premium'] else 'base'),
            'fuente': node.site, 'recurso': kind, 'ruta_anterior': old,
            'origen': origin, 'evidencia': evidence,
            'mapeo_historico': ' · '.join(self.historical.get(spec['id'], [])) if kind == 'thumbnail' else '',
            'ruta_nueva': new, 'estado': status, 'nota': note,
        })

    def job(self, route, previous, spec, method, effect=''):
        from montajes import LASER_SIZES

        if route in self.jobs:
            if self.jobs[route]['old'] != previous:
                raise ValueError(f'Colisión entre recursos en {route}')
            return
        if method == 'mount' and spec['id'] == TORRE and not previous:
            frames = [{'retina': False, 'index': 0, 'suffix': '', 'size': UNDERTOW_SIZE}]
        else:
            frames = self.res.frames(previous)
        if method == 'mount' and previous in LASER_SIZES:
            for frame in frames:
                scale = 2 if frame['retina'] else 1
                frame['previous_size'] = frame['size']
                frame['size'] = tuple(scale*v for v in LASER_SIZES[previous])
        if method == 'mount' and spec['chassis'] in MODELOS:
            frames = fotogramas(spec['chassis'])
        if method == 'store':
            frames = [{'retina': False, 'index': 0, 'suffix': '', 'size': (180, 180)},
                      {'retina': True, 'index': 0, 'suffix': '@2x', 'size': (360, 360)}]
        self.jobs[route] = {**spec, 'method': method, 'old': previous, 'effect': effect,
                            'output': frames, 'frames': len({f['index'] for f in frames})}

    def direct(self, spec, key, node):
        old = node.t[1]
        if old in DOCUMENTED:
            self.record(spec, node, key, old, old, 'conservado')
            return
        if key == 'thumbnail':
            method, label = 'store', spec['id']
        elif key == 'hardpoint sprite':
            method, label = 'mount', spec['chassis']
        elif key == 'icon':
            method = 'icon'
            label = ' '.join((spec['faction'], old.split('/')[-1], spec['warhead']))
        else:
            method = {'ballistic': 'round', 'missile': 'missile'}.get(spec['kind'], 'beam')
            label = ' '.join((spec['faction'], old.split('/')[-1], spec['warhead'], spec['kind']))
        new = f'{NAMESPACES[key]}/{slug(label)}'
        self.job(new, old, spec, method)
        self.edit(node, new)
        self.record(spec, node, key, old, new, 'sustituido')

    def undertow_mount(self, spec, node):
        # La base histórica solo declaraba el proyectil. Insertar la imagen en
        # el mismo bloque sin tocar desplazamiento, alcance ni giro.
        route = f"{NAMESPACES['hardpoint sprite']}/{slug(TORRE)}"
        path, line = line_site(node)
        if not node.local or spec['offset'] != (0, 0):
            raise ValueError('Revisar el montaje de Undertow')
        self.insertions[path][line] = route
        self.job(route, '', spec, 'mount')
        self.record(spec, node, 'hardpoint sprite', '', route, 'añadido', 'Boca centrada en el pivote')

    def effect(self, spec, node):
        effect = node.t[1]
        root = self.effects[effect]
        sprite = next(c for c in root.children if c.t[0] == 'sprite')
        own = effect in self.local_effects and effect.startswith('BSG ')
        label = effect if own else f"{spec['faction']} {effect}"
        new = f"{NAMESPACES['effect']}/{slug(label)}"
        self.job(new, sprite.t[1], spec, 'effect', effect)
        new_id = effect
        if own:
            self.edit(sprite, new)
        else:
            new_id = 'Cyrannus arsenal ' + label
            self.clones[new_id] = (root, sprite, new)
            self.edit(node, new_id)
        self.record(spec, node, node.t[0], sprite.t[1], new, 'sustituido', f'{effect} → {new_id}')
        for sound in root.children:
            if sound.t[0] == 'sound':
                self.sound(spec, sound, f'efecto {effect}')

    def sound(self, spec, node, use):
        name = node.t[1]
        location = 'Endless Sky 0.11.4'
        evidence = 'Efecto sonoro del juego base'
        if any((self.base/'sounds').glob(name + '*')):
            location = 'complemento'
            evidence = 'Archivo existente. Origen sin verificar por pista'
        self.audio.append(dict(id=spec['id'], uso=use, sonido=name, recurso=location,
                               evidencia=evidence, fuente=node.site))

    def make(self):
        inherited = set()
        effective, ships, ship_roots, _ = AUDIT['index'](self.nodes)
        AUDIT['validate_bases'](ships, effective)
        for ship_id, roots in ship_roots.items():
            if any(root.local for root in roots):
                inherited.update(name for name, count in ships[ship_id].gear.items()
                                 if count > 0 and name in effective and effective[name].weapon
                                 and name not in self.sources)
        for name in sorted(self.sources.keys() | inherited):
            data = self.outfits[name]
            root = data['root']
            weapons = sum(data['weapon'].values(), [])
            source = self.sources.get(name, self.history[name][-1].site.split(':', 1)[0])
            is_ammo = ('missile_arsenal' in source or name in AMMO) and not weapons
            if not weapons and not is_ammo and name != CARABINA:
                continue
            spec = manufacture(name, next((b for f in reversed(self.history[name])
                               for b in f.children if b.t[0] == 'weapon'), None), source)
            if name == TORRE and 'hardpoint sprite' not in data['weapon']:
                spec['fixed'] = False
                self.undertow_mount(spec, data['weapon']['sprite'][0])
            for node in [*root.get('thumbnail', []), *weapons]:
                key = node.t[0]
                if len(node.t) < 2:
                    continue
                if name in inherited:
                    if key in NAMESPACES and key != 'effect':
                        self.record(spec, node, key, node.t[1], node.t[1], 'heredado',
                                    'ID externo instalado en naves locales')
                    elif key.endswith(' effect'):
                        effect = self.effects[node.t[1]]
                        route = first(effect, 'sprite')
                        if route:
                            self.record(spec, node, key, route, route, 'heredado', node.t[1])
                        for sound in effect.children:
                            if sound.t[0] == 'sound':
                                self.sound(spec, sound, f'efecto heredado {node.t[1]}')
                    elif key == 'submunition':
                        self.submunitions.append((name, node.t[1], 'heredado', node.site))
                    elif key == 'sound':
                        self.sound(spec, node, 'arma heredada')
                    continue
                if key in NAMESPACES and key != 'effect':
                    self.direct(spec, key, node)
                elif key.endswith(' effect'):
                    self.effect(spec, node)
                elif key == 'sound':
                    self.sound(spec, node, 'arma')
                elif key == 'submunition':
                    self.submunitions.append((name, node.t[1], 'local', node.site))
        local_hidden = [x for x in self.submunitions if x[2] == 'local']
        if local_hidden:
            raise ValueError(f'Revisar las submuniciones locales: {local_hidden}')
        return self

    def patched(self, relative):
        raw = (self.base/relative).read_bytes()
        bom = b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
        lines = raw.decode('utf-8-sig').splitlines(keepends=True)
        for idx, (_, old, new) in self.edits[relative].items():
            lines[idx] = replace_token(lines[idx], 1, old, new)
        for idx, route in sorted(self.insertions.get(relative, {}).items(), reverse=True):
            line = lines[idx]
            indent = line[:len(line)-len(line.lstrip())]
            end = line[len(line.rstrip('\r\n')):]
            lines.insert(idx, f'{indent}"hardpoint sprite" "{route}"{end}')
        return bom + ''.join(lines).encode()

    def clone_text(self):
        result = ['# Efectos visuales del arsenal de Cyrannus. Véase docs/arsenal_propio/.\n']
        for new_id, (root, sprite, new) in sorted(self.clones.items()):
            path, start = line_site(root)
            loc = self.base if root.local else self.game
            lines = (loc/path).read_text(encoding='utf-8-sig').splitlines()
            _, change = line_site(sprite)
            result.append(f'\n# {root.t[1]} · {root.site}\n')
            result.append(replace_token(lines[start], 1, root.t[1], new_id) + '\n')
            for idx in range(start+1, len(lines)):
                line = lines[idx]
                if line and not line[0].isspace():
                    break
                if not line.strip():
                    continue
                if idx == change:
                    line = replace_token(line, 1, sprite.t[1], new)
                result.append(line + '\n')
        return ''.join(result).encode()

    def print_summary(self):
        print('Recursos gráficos', Counter(j['method'] for j in self.jobs.values()))
        print('Equipos', len({i['id'] for i in self.inventory if i['estado'] != 'heredado'}))
        print('Montajes de referencia', Counter(i['ruta_anterior'] for i in self.inventory
                                                if i['ruta_anterior'] in GENERIC and i['estado'] == 'sustituido'))
        print('Submuniciones', self.submunitions)
        print('Arte documentado', sorted({i['ruta_anterior'] for i in self.inventory if i['estado'] == 'conservado'}))


def write_csv(path, rows):
    with path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def render(route, job, repo):
    from modelar import chassis, ordnance, raster
    from renderizar import draw
    from arte import tile, fit_mount, fit_store
    from montajes import LASER_SIZES, laser, mining

    from torretas.cenital import CHASIS, exportar

    method = job['method']
    equipment = method in {'store', 'mount'}
    prototype = equipment and job['chassis'] in CHASIS
    generated = tile(repo, job['chassis']) if equipment and not prototype else None
    render_store = None
    for frame in reversed(job['output']):
        size = tuple(frame['size'])
        retina = 2 if frame['retina'] else 1
        if prototype:
            img = exportar(repo, job, size)
        elif method == 'mount' and job['old'] in LASER_SIZES:
            img = laser(size, scaled_offset(job, retina), job)
        elif method == 'mount' and job['kind'] == 'mining':
            img = mining(size, scaled_offset(job, retina), job)
        elif generated and method == 'mount':
            img = fit_mount(generated, size, scaled_offset(job, retina), job)
        elif generated and method == 'store':
            if render_store is None:
                render_store = fit_store(generated, (360, 360), job, tile(repo, job['chassis'], '-tienda'))
            img = render_store if size == (360, 360) else render_store.resize(size, Image.Resampling.LANCZOS)
        elif method in {'store', 'mount'}:
            supersample = 2 if method == 'store' else 4
            if method != 'store' or render_store is None:
                is_store = method == 'store'
                mesh = (ordnance(job) if job['kind'] in {'magazine', 'warhead'}
                        else chassis(job, is_store))
                canvas = tuple(supersample*v for v in size)
                offset = scaled_offset(job, retina*supersample)
                img = raster(mesh, canvas, 'store' if is_store else 'mount', job['mouth'], offset)
                img = img.resize(size, Image.Resampling.LANCZOS)
                if is_store:
                    render_store = img
            else:
                img = render_store.resize(size, Image.Resampling.LANCZOS)
        else:
            oversized = tuple(2*v for v in size)
            img = draw(job, oversized, frame['index'], frame['index']).resize(size, Image.Resampling.LANCZOS)
        if not img.getbbox():
            raise ValueError(f'Render vacío: {route}')
        filename = repo/'images'/f"{route}{frame['suffix']}.png"
        filename.parent.mkdir(parents=True, exist_ok=True)
        info = PngImagePlugin.PngInfo()
        info.add(b'sRGB', b'\x00')
        img.save(filename, pnginfo=info, optimize=True)


def scaled_offset(job, scale):
    return tuple(scale*v for v in job['offset'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', required=True, type=Path, help='Checkout limpio en el SHA base')
    parser.add_argument('--juego', required=True, type=Path, help='Raíz de Endless Sky 0.11.4')
    parser.add_argument('--repo', type=Path, default=REPO)
    parser.add_argument('--inventario', action='store_true', help='Solo audita la edición base')
    parser.add_argument('--sin-render', action='store_true', help='Regenera datos e inventario')
    opts = parser.parse_args()
    plan = Plan(opts.base, opts.juego).make()
    plan.print_summary()
    if opts.inventario:
        return
    output = opts.repo/'docs/arsenal_propio'
    write_csv(output/'inventario.csv', plan.inventory)
    write_csv(output/'audio.csv', plan.audio)
    (output/'recursos.json').write_text(json.dumps(plan.jobs, ensure_ascii=False, indent=2)+'\n')
    for path in plan.edits:
        (opts.repo/path).write_bytes(plan.patched(path))
    (opts.repo/CLONES).write_bytes(plan.clone_text())
    if not opts.sin_render:
        from concurrent.futures import ProcessPoolExecutor
        from functools import partial
        with ProcessPoolExecutor(max_workers=4) as pool:
            list(pool.map(partial(render, repo=opts.repo), plan.jobs, plan.jobs.values(), chunksize=4))


if __name__ == '__main__':
    main()
