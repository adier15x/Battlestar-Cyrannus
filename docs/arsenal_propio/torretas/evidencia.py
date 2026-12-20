"""Lee dos ensayos. Conserva en local las imágenes que contienen la Proton de referencia."""
from math import dist
from pathlib import Path
import argparse
from PIL import Image, ImageDraw, ImageFont

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('antes', type=Path)
parser.add_argument('despues', type=Path)
series = parser.add_mutually_exclusive_group()
series.add_argument('--segunda', dest='serie', action='store_const', const='segunda')
series.add_argument('--tercera', dest='serie', action='store_const', const='tercera')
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
    names = {model: model.split()[0] for family, model in catalog}
    cylons = [model for family, model in catalog if family in ('cylon', 'mineria')]
angles = (0, 90, 180, 270, 45)


def page(w, h):
    return Image.new('RGB', (w, h), '#111c28')


def label(im, x, y, text, color=gray, size=15, bold=False):
    font = 'DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'
    ImageDraw.Draw(im).text((x, y), text, font=ImageFont.truetype(font, size), fill=color)


def rows(folder):
    return [line for line in (folder/'log').read_text().splitlines() if line.startswith(('PUERTO,','MINA,','BOCA,'))]


trace = rows(after)
assert trace == rows(before), 'Diferencia en la traza del motor'
mounts, ores, origins = {}, [], {}
for row in trace:
    kind, *data = row.split(',')
    if kind == 'PUERTO':
        key, phase, tick, x, y, angle, near = data
        mounts[key, phase] = int(tick), float(x), float(y), float(angle), float(near)
    elif kind == 'BOCA':
        origins[data[0]] = float(data[1])
    else:
        ores.append(','.join(data))
assert len(origins) == (2*(len(names)+1)+len(cylons))*len(angles) and max(origins.values()) < .001
assert len(mounts) == 4*len(origins)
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
(OUT/'mina.csv').write_text('tick,casco_veta,bultos,unidades_fuera,bodega\n'+'\n'.join(ores)+'\n')


def shot(folder, key, phase, w, h, centered=True):
    _, x, y, _, _ = mounts[key, phase]
    with Image.open(folder/'raw'/f'{key}-{phase}.ppm') as frame:
        assert frame.size == (1320, 800)
        x, y = (660 + round(x), 400 + round(y)) if centered else (660, 400)
        return frame.crop((x-w//2, y-h//2, x+w//2, y+h//2))


def close(folder, key, phase):
    return shot(folder, key, phase, 24, 24).resize((144, 144), Image.Resampling.NEAREST)


for i, name in enumerate(names.values(), 1):
    for folder, era in ((before, 'antes'), (after, 'despues')):
        with Image.open(folder/'raw'/f'tienda{i}.ppm') as frame:
            assert frame.size == (1320, 800)
            frame.save(OUT/f'{era}-{name.replace(" ", "-")}.png', optimize=True)

for hull, short in [('Colonial Halberd','Halberd'), ('Colonial Glaive','Glaive'), ('Cylon Jormung','Jormung')]:
    ids = cylons if short == 'Jormung' else names
    height = 376 if short == 'Jormung' else 212
    panel = page(1110, 94+height*len(ids))
    label(panel, 18, 12, hull, bright, 23, True)
    label(panel, 18, 46, 'Reposo a 0°   /   Recortes del motor   /   Acercamientos sin interpolación')
    for x, txt in [(162,'Antes · 1×'),(374,'Después · 1×'),(594,'Antes · 6×'),(764,'Después · 6×'),(934,'Disparo · 6×')]:
        label(panel, x, 73, txt, blue)
    for i, model in enumerate(ids):
        key = f'{hull}-{model}-0'
        y = 96 + height*i
        label(panel, 16, y+height//2-12, names[model], bright, 16, True)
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
            label(turns, 10, y+42, names[model], bright, 14, True)
            label(turns, 10, y+65, str(angle)+'°', blue, 18)
            for k, d in enumerate((before,after)):
                turns.paste(shot(d,key,'reposo',144,144), (136+153*k,y))
            for k, phase in enumerate(('reposo','reposo','giro','disparo','salida')):
                turns.paste(close(after if k else before,key,phase),(442+153*k,y))
    turns.save(OUT/f'{short}-giros.png', optimize=True)

frames = []
for p in sorted((after/'raw').glob('mina*.ppm')):
    with Image.open(p) as im:
        frames.append(im.crop((388,116,932,684)))
assert len(frames) == len(ores)
frames[0].save(OUT/'hierro.webp', save_all=True, append_images=frames[1:], lossless=True, duration=50, loop=0)
