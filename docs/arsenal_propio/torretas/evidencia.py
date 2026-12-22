"""Lee dos ensayos. Conserva en local las imágenes que contienen la Proton de referencia."""
from math import dist
from pathlib import Path
import argparse
import gzip
from PIL import Image, ImageDraw, ImageFont

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('antes', type=Path)
parser.add_argument('despues', type=Path)
series = parser.add_mutually_exclusive_group()
series.add_argument('--segunda', dest='serie', action='store_const', const='segunda')
series.add_argument('--tercera', dest='serie', action='store_const', const='tercera')
series.add_argument('--cuarta', dest='serie', action='store_const', const='cuarta')
series.add_argument('--quinta', dest='serie', action='store_const', const='quinta')
series.add_argument('--sexta', dest='serie', action='store_const', const='sexta')
args = parser.parse_args()
HERE = Path(__file__).resolve().parent
OUT = (HERE / (args.serie or '')) / 'pruebas'
OUT.mkdir(exist_ok=True)
before, after = args.antes, args.despues
blue, bright, gray = '#80d6ea', '#f1f3ef', '#b4c3d1'
F, J, H = 'Falcon Medium Cannon Battery', 'Jugulator Heavy Cannon Battery', 'Honey Badger Industrial Heavy Cannon Battery'
names = {F: 'Falcon', J: 'Jugulator', H: 'Honey Badger', F.replace('Falcon', 'Falcon-P'): 'Falcon-P',
         J.replace('Jugulator', 'Jugulator-P'): 'Jugulator-P'}
cylons = [J]
if args.serie:
    catalog = [row.split('\t') for row in (HERE/args.serie/'catalogo.tsv').read_text().splitlines()]
    def short_name(model):
        if model.endswith(('(Shield)', '(Hull)')):
            name = model.split()[-3]
            if name == 'XL':
                name = 'Saturation'
            if name == 'Missile':
                name = model.split()[0] + '-H'
            return name + '-' + model.split()[-1].strip('()')
        return model.split()[0]
    names = {model: short_name(model) for family, model in catalog}
    assert len(set(names.values())) == len(catalog)
    cylons = [model for family, model in catalog if family in ('cylon', 'mineria')]
angles = (0, 90, 180, 270, 45)


def page(w, h):
    return Image.new('RGB', (w, h), '#111c28')


def label(im, x, y, text, color=gray, size=15, bold=False):
    font = 'DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'
    ImageDraw.Draw(im).text((x, y), text, font=ImageFont.truetype(font, size), fill=color)


def rows(folder):
    return [line for line in (folder/'log').read_text().splitlines() if line.startswith(('PUERTO,','MINA,','BOCA,','CARGA,','SALVA,'))]


def burst_length(key):
    if args.serie != 'sexta':
        return 1
    if 'Deluge Battery' in key:
        return 3
    if 'Saturation XL Battery' in key:
        return 4
    return 2


bursts = {}
trace = rows(after)
assert trace == rows(before), 'Diferencia en la traza del motor'
mounts, ores, origins, loads = {}, [], {}, {}
for row in trace:
    kind, *data = row.split(',')
    if kind == 'PUERTO':
        key, phase, tick, x, y, angle, near = data
        mounts[key, phase] = int(tick), float(x), float(y), float(angle), float(near)
    elif kind == 'BOCA':
        origins[data[0]] = float(data[1])
    elif kind == 'SALVA':
        key, index, tick, left, error = data
        shots = bursts.setdefault(key, [])
        assert int(index) == len(shots)+1 and int(left) == burst_length(key)-int(index)
        assert float(error) < .001 and (not shots or int(tick)-int(shots[-1][2]) == 12)
        shots.append(data)
    elif kind == 'CARGA':
        key, ammo, loaded, left = data
        assert key not in loads and (loaded, left) == (str(burst_length(key)), '0')
        size = 'Heavy' if args.serie == 'quinta' and 'Medium Support' not in key else 'Medium'
        if args.serie == 'sexta':
            size = 'XL'
        variant = 'Shield' if '(Shield)' in key else 'Hull'
        assert f'({variant})' in key and ammo == f'BSG {size} {variant} Warhead'
        loads[key] = ','.join(data)
    else:
        ores.append(','.join(data))
hulls = [('Colonial Halberd','Halberd'), ('Colonial Glaive','Glaive'), ('Cylon Jormung','Jormung')]
selection = {short: list(names) if short != 'Jormung' else cylons for _,short in hulls}
if args.serie == 'quinta':
    hulls.extend([('Colonial Aesir','Aesir'), ('Colonial Vanir','Vanir')])
    selection['Aesir'] = selection['Vanir'] = list(names)
    selection['Halberd'] = selection['Glaive'] = [m for m in names if 'Medium Support' in m]
if args.serie == 'sexta':
    hulls = [('Colonial Battlestar','Battlestar'), ('Colonial Minerva','Minerva'), ('Cylon Basestar','Basestar')]
    selection = {'Battlestar':list(names), 'Minerva':list(names), 'Basestar':cylons}
expected = {f'{hull}-{model}-{angle}' for hull,short in hulls
            for model in selection[short] + ([] if short in ('Jormung','Basestar') else ['Proton Turret'])
            for angle in angles}
assert set(origins) == expected and max(origins.values()) < .001
assert len(mounts) == 4*len(origins)
if args.serie == 'sexta':
    assert set(bursts) == set(loads) and sum(map(len, bursts.values())) == 280
    table = ['caso,misil,tick,restantes,error_boca']
    for key, shots in bursts.items():
        assert len(shots) == burst_length(key) and int(shots[0][2]) == mounts[key,'disparo'][0]
        table.extend(','.join(shot) for shot in shots)
    (OUT/'salvas.csv').write_text('\n'.join(table)+'\n')
counts = {'cuarta':(245,70), 'quinta':(170,150), 'sexta':(110,100)}
if args.serie in counts:
    assert (len(origins),len(loads)) == counts[args.serie]
    assert set(loads) == {key for key in origins if '(Shield)' in key or '(Hull)' in key}
    (OUT/'cargas.csv').write_text('caso,ojiva,cargadas,restantes\n'+'\n'.join(loads.values())+'\n')
table = ['caso,tick_reposo,tick_giro,tick_disparo,tick_salida,x,y,grados_reposo,grados_giro,grados_disparo,vecino,error_boca']
for key, error in origins.items():
    states = [mounts[key, phase] for phase in ('reposo','giro','disparo','salida')]
    assert max(dist(states[0][1:3], s[1:3]) for s in states) < .001
    assert abs(states[0][3] % 360 - int(key.split('-')[-1])) < .01
    assert abs(states[0][3] - states[1][3]) >= 9.99
    assert all(a[0] < b[0] for a,b in zip(states, states[1:]))
    table.append(','.join(map(str, [key, *(s[0] for s in states), *states[0][1:3],
                                    *(s[3] for s in states[:3]), states[0][4], error])))
(OUT/'vuelo.csv').write_text('\n'.join(table)+'\n')
if ores:
    (OUT/'mina.csv').write_text('tick,casco_veta,bultos,unidades_fuera,bodega\n'+'\n'.join(ores)+'\n')


def raw(path):
    # Permite comprimir los PPM con gzip entre ensayos sin alterar los píxeles.
    if path.exists():
        return Image.open(path)
    with gzip.open(str(path)+'.gz') as stream:
        image = Image.open(stream)
        image.load()
        return image


def shot(folder, key, phase, w, h, centered=True):
    _, x, y, _, _ = mounts[key, phase]
    with raw(folder/'raw'/f'{key}-{phase}.ppm') as frame:
        assert frame.size == (1320, 800)
        x, y = (660 + round(x), 400 + round(y)) if centered else (660, 400)
        return frame.crop((x-w//2, y-h//2, x+w//2, y+h//2))


def close(folder, key, phase):
    return shot(folder, key, phase, 24, 24).resize((144, 144), Image.Resampling.NEAREST)


for i, name in enumerate(names.values(), 1):
    for folder, era in ((before, 'antes'), (after, 'despues')):
        with raw(folder/'raw'/f'tienda{i}.ppm') as frame:
            assert frame.size == ((1880, 1110) if len(names) > 10 else (1320, 800))
            frame.save(OUT/f'{era}-{name.replace(" ", "-")}.png', optimize=True)

def panels(hull, short, ids, category=''):
    height = 376 if short in ('Jormung','Aesir','Vanir') else 212
    if args.serie == 'sexta':
        height = 510
    if category:
        short += '-' + category
    panel = page(1110, 94+height*len(ids))
    label(panel, 18, 12, hull, bright, 23, True)
    label(panel, 18, 46, 'Reposo a 0°   /   Recortes del motor   /   Acercamientos sin interpolación')
    for x, txt in [(162,'Antes · 1×'),(374,'Después · 1×'),(594,'Antes · 6×'),(764,'Después · 6×'),(934,'Disparo · 6×')]:
        label(panel, x, 73, txt, blue)
    for i, model in enumerate(ids):
        key = f'{hull}-{model}-0'
        y = 96 + height*i
        label(panel, 16, y+height//2-12, names[model], bright, 12 if len(names[model]) > 13 else 16, True)
        for x, d in [(162,before),(374,after)]:
            panel.paste(shot(d,key,'reposo',202,height-10,False), (x,y))
        for x, d, phase in [(594,before,'reposo'),(764,after,'reposo'),(934,after,'disparo')]:
            panel.paste(close(d,key,phase),(x,y+height//2-77))
    panel.save(OUT/f'{short}.png', optimize=True)
    turns = page(1210, 80+166*len(ids)*len(angles))
    label(turns, 16, 8, hull + '   /   Giro y salida del proyectil', bright, 22, True)
    for x, txt in enumerate(('Antes · 1×','Ahora · 1×','Antes · 6×','Reposo · 6×','Giro · 6×','Disparo · 6×','Tick siguiente · 6×')):
        label(turns, 136+153*x, 49, txt, blue, 14)
    for i, model in enumerate(ids):
        for j, angle in enumerate(angles):
            key = f'{hull}-{model}-{angle}'
            y = 77 + 166*(i*len(angles)+j)
            label(turns, 10, y+42, names[model], bright, 11 if len(names[model]) > 13 else 14, True)
            label(turns, 10, y+65, str(angle)+'°', blue, 18)
            for k, d in enumerate((before,after)):
                turns.paste(shot(d,key,'reposo',144,144), (136+153*k,y))
            for k, phase in enumerate(('reposo','reposo','giro','disparo','salida')):
                turns.paste(close(after if k else before,key,phase),(442+153*k,y))
    turns.save(OUT/f'{short}-giros.png', optimize=True)

for hull, short in hulls:
    ids = selection[short]
    if args.serie == 'cuarta':
        groups = {'baterias': [], 'premium': [], 'misiles': []}
        for model in ids:
            key = 'misiles' if model.endswith(')') else 'premium' if '-P ' in model else 'baterias'
            groups[key].append(model)
        for group, members in groups.items():
            panels(hull, short, members, group)
    else:
        panels(hull, short, ids)

frames = []
files = sorted((after/'raw').glob('mina*.ppm*'))
for i, p in enumerate(files):
    stem = f'mina{10000+i}.ppm'
    assert p.name in (stem, stem+'.gz')
    with raw(p.with_name(stem)) as im:
        frames.append(im.crop((388,116,932,684)))
assert len(frames) == len(ores)
if frames:
    frames[0].save(OUT/'hierro.webp', save_all=True, append_images=frames[1:], lossless=True, duration=50, loop=0)
