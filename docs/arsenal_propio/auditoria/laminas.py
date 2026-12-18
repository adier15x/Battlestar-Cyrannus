"""Láminas reproducibles de arte y de fotogramas sin reencuadre en crudo."""
import argparse
from collections import defaultdict
import csv
from itertools import combinations
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

from semantica import documents


def sprite(repo, name, suffix=''):
    return Image.open(repo/'images'/f'{name}{suffix}.png').convert('RGBA')


def center(canvas, png, x, y):
    canvas.paste(png, (round(x-png.width/2), round(y-png.height/2)), png)


def label(draw, where, value, size=14, color='#dce6f2'):
    draw.text(where, value, fill=color, font=ImageFont.truetype('DejaVuSans.ttf', size))


def ports(repo):
    options = {}
    for nodes in documents(repo).values():
        for node in nodes:
            if node.tokens[0] != 'ship' or len(node.tokens) != 2:
                continue
            ship = node.tokens[1]
            model = next((c.tokens[1] for c in node.children if c.tokens[0] == 'sprite'), None)
            if not model:
                continue
            slots = [c.tokens for c in node.children if c.tokens[0] == 'turret' and len(c.tokens) >= 3]
            for slot in slots:
                if len(slot) < 4:
                    continue
                x, y = map(float, slot[1:3])
                others = [tuple(map(float, s[1:3])) for s in slots if s is not slot]
                nearest = min((np.hypot(x-nx, y-ny) for nx, ny in others), default=None)
                options.setdefault(slot[3], (ship, model, x, y, nearest))
    return options


def review(repo, base, output):
    jobs = json.loads((repo/'docs/arsenal_propio/recursos.json').read_text())
    stores = {job['id']: key for key, job in jobs.items() if job['method'] == 'store'}
    stores['BSG Industrial Torreta tractora de estiba Remos'] = 'outfit/cyrannus_expansion/industrial_remos'
    folders = defaultdict(list)
    factory = ports(repo)
    masks = {}
    rows = []
    changes = []
    for name, job in jobs.items():
        if job['method'] != 'mount':
            continue
        img = sprite(repo, name)
        rgba = np.array(img)
        alpha = rgba[:, :, 3]
        mask = alpha >= 128
        masks[name] = mask
        ys, xs = mask.nonzero()
        origin = (img.width/2+job['offset'][0], img.height/2-job['offset'][1])
        reach = np.hypot(xs+.5-origin[0], ys+.5-origin[1]).min()
        box = (xs.max()-xs.min()+1, ys.max()-ys.min()+1)
        if job['kind'] in {'ballistic', 'missile'}:
            group = f"{job['faction']}-{job['kind']}"
        else:
            group = 'Opticas-y-tractora'
        dock = factory.get(job['id'])
        if dock is None and job['kind'] == 'missile':
            sibling = ' (Hull)' if job['id'].endswith('(Shield)') else ' (Shield)'
            dock = factory.get(job['id'].rsplit(' (', 1)[0]+sibling)
        siblings = [key for id, key in stores.items() if id.split(' (')[0] == job['id'].split(' (')[0]]
        if job['kind'] == 'ballistic':
            siblings.extend(key for id, key in stores.items() if id.replace('-P ', ' ') == job['id'] and '-P ' in id)
        entry = (name, job, img, origin, box, dock, siblings)
        folders[group].append(entry)
        actual_2x = (repo/'images'/f'{name}@2x.png').is_file()
        rows.append((job['id'], job['faction'], job['kind'], job['heavy'], img.width, img.height,
                     *box, mask.sum(), (alpha == 0).sum(), ((alpha > 0) & (alpha < 32)).sum(),
                     *origin, f'{reach:.3f}', actual_2x, dock[0] if dock else '',
                     dock[2] if dock else '', dock[3] if dock else '',
                     f'{dock[4]:.2f}' if dock and dock[4] is not None else ''))
        if (base/'images'/f'{name}.png').read_bytes() != (repo/'images'/f'{name}.png').read_bytes():
            changes.append(entry)
    for group, entries in folders.items():
        entries.sort(key=lambda e: (e[1]['heavy'], e[1]['id']))
        page = Image.new('RGB', (1120, 52+228*((len(entries)+1)//2)), '#151e29')
        draw = ImageDraw.Draw(page)
        label(draw, (14, 11), group.replace('-', ' · '), 21)
        label(draw, (14, 34), 'Vuelo cenital · PNG íntegro 1× · gris ×2 por vecino más próximo · + pivote / + origen', 12)
        for i, (name, job, img, origin, box, dock, icons) in enumerate(entries):
            x, y = 10+560*(i % 2), 52+228*(i//2)
            draw.rounded_rectangle((x,y,x+541,y+217), 8, fill='#263448')
            label(draw, (x+10,y+9), job['id'], 15)
            for j, shade in enumerate(('#141a22', '#b9bdc3', '#303944')):
                bx = x+8+j*74
                draw.rectangle((bx,y+30,bx+70,y+115),fill=shade)
                if j < 2:
                    center(page, img, bx+35, y+72)
                elif dock:
                    _, model, hx, hy, _ = dock
                    image_name = repo/'images'/f'{model}.png'
                    if image_name.is_file():
                        hull = sprite(repo, model)
                        cx, cy = hull.width/2+hx, hull.height/2+hy
                        patch = hull.crop((int(cx)-35, int(cy)-42, int(cx)+35, int(cy)+43))
                        center(page, patch, bx+35, y+72)
                    center(page, img, bx+35, y+72)
                label(draw, (bx,y+120), ('Oscuro 1×','Claro 1×','Casco 1×')[j], 11)
            gray = ImageOps.grayscale(img.convert('RGB')).convert('RGBA')
            gray.putalpha(img.getchannel('A'))
            gray = gray.resize((2*img.width, 2*img.height), Image.Resampling.NEAREST)
            cx, cy = x+289, y+74
            center(page, gray, cx, cy)
            ox, oy = cx+2*(origin[0]-img.width/2), cy+2*(origin[1]-img.height/2)
            for px, py, color in ((cx, cy, '#ffc066'), (ox, oy, '#64eadb')):
                draw.line((px-4,py,px+4,py),fill=color)
                draw.line((px,py-4,px,py+4),fill=color)
            label(draw, (x+251,y+119), 'Grises ×2', 11)
            for j, icon in enumerate(icons[:2]):
                pic = sprite(repo, icon)
                pic.thumbnail((82,87))
                center(page, pic, x+385+87*j, y+75)
                label(draw, (x+352+87*j,y+119), 'Tienda' if j == 0 else 'Variante', 11)
            width, height = box
            label(draw, (x+13,y+150), f'{width} × {height} px de huella · '+('PNG @2x nativo' if (repo/'images'/f'{name}@2x.png').is_file() else 'sin montaje @2x'), 12)
            if (repo/'images'/f'{name}@2x.png').is_file():
                center(page, sprite(repo, name, '@2x'), x+300, y+175)
            label(draw, (x+13,y+174), f'{dock[0]} (puerto de fábrica)' if dock else 'Sin puerto preinstalado localizado en naves base del complemento', 12)
            label(draw, (x+13,y+196), f"{job['faction']} · {job['kind']}"+(' · pesado' if job['heavy'] else ''), 11)
        page.save(output/f'{group}.png')
    pairs = []
    for a, b in combinations(masks, 2):
        ia, ib = masks[a], masks[b]
        if ia.shape == ib.shape:
            pairs.append(((ia&ib).sum()/(ia|ib).sum(), Path(a).name, Path(b).name))
    with (output/'siluetas.csv').open('w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(('id','faccion','familia','pesado','lienzo_x','lienzo_y','huella_x','huella_y','px_opacos','px_alfa_0','px_alfa_bajo',
                         'origen_x','origen_y','distancia_alfa128','@2x','casco_fabrica','puerto_x','puerto_y','puerto_vecino_px'))
        writer.writerows(rows)
    with (output/'pares-silueta.csv').open('w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(('IoU_alpha128','montaje_1','montaje_2'))
        writer.writerows(sorted(pairs, reverse=True))
    page = Image.new('RGB', (700, 42+100*len(changes)), '#18222f')
    draw = ImageDraw.Draw(page)
    label(draw, (15,9), 'Correcciones de montaje · d67592b / candidata', 21)
    for i, (name, job, new, *_) in enumerate(changes):
        old = sprite(base, name)
        for j, png in enumerate((old, new)):
            center(page, png, 243+j*225, 91+i*100)
            center(page, png.resize((3*png.width, 3*png.height), Image.Resampling.NEAREST), 336+j*225, 91+i*100)
        label(draw, (10,61+i*100), job['id'].replace('Mining Laser Turret','minería'), 12)
        label(draw, (217,122+i*100), '1×       ×3 inspección', 11)
        label(draw, (441,122+i*100), '1×       ×3 inspección', 11)
    page.save(output/'correcciones.png')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('repo', type=Path)
    p.add_argument('revisada', type=Path)
    p.add_argument('salida', type=Path)
    args = p.parse_args()
    args.salida.mkdir(parents=True, exist_ok=True)
    review(args.repo, args.revisada, args.salida)
