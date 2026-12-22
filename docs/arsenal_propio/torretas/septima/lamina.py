"""Láminas de texturas y medición de radios. El argumento apunta a la sexta serie."""
import json
from math import ceil, hypot
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
from piezas import CATALOGO, FICHAS, SEPTIMA

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OLD = Path(sys.argv[1])
BG, NAVY, EDGE, LIGHT, SOFT, GOLD = '#0a111d', '#101e2f', '#2a4053', '#eff7ff', '#93b2c9', '#ffb358'


def label(img, xy, text, size=16, color=LIGHT, anchor='lm', style='Sans'):
    font = ImageFont.truetype('DejaVu'+style+'.ttf', size)
    ImageDraw.Draw(img).text(xy, text, font=font, fill=color, anchor=anchor)


def place(img, sprite, x, y):
    img.paste(sprite, (x-sprite.width//2, y-sprite.height//2), sprite)


def store(root, key, scale=False):
    filename = key + ('@2x.png' if scale else '.png')
    return Image.open(root/'images/outfit/cyrannus_arsenal'/filename).convert('RGBA')


def cover():
    grid = [
        ('G2Dual', 'G2 Dual', 'Láser doble'), ('R4Dual', 'R4 Dual', 'Turboláser'),
        ('BC Cylon', 'BC Cylon', 'Láser doble'), ('BC col', 'BC Colonial', 'Láser minero'),
        ('Storm ', 'Storm', 'Autocañón'), ('Tornado-P', 'Tornado-P', 'Autocañón'),
        ('Ravager ', 'Ravager', 'Autocañón'), ('Gopher', 'Gopher', 'Autocañón industrial'),
        ('Wasp Launcher (Hull)', 'Wasp', 'Lanzador colonial'), ('Zephyr Launcher (Shield)', 'Zephyr', 'Lanzador colonial'),
        ('Hydra Launcher (Shield)', 'Hydra', 'Lanzador cylon'), ('Eviscerator Tube (Hull)', 'Eviscerator', 'Tubo cylon'),
        ('Archive Lance', 'Archive Lance', 'Lanza de pulso'), ('Undertow Extraction', 'Undertow', 'Torre de extracción'),
        ('BSG Nuclear Hull Warhead', 'Nuclear', 'Ojiva de casco'), ('BSG XL Shield Magazine', 'XL', 'Cargador de escudo')]
    img = Image.new('RGB', (1176, 1370), BG)
    d = ImageDraw.Draw(img)
    label(img, (43, 44), 'CYRANNUS    /    SERIE  07', 19, GOLD, style='SansMono-Bold')
    label(img, (40, 97), 'Torretas y armamento', 45, style='Sans-Bold')
    label(img, (1134, 103), 'SELECCIÓN   /   16 DE 114', 17, SOFT, 'rm', 'SansMono')
    for i, (match, name, kind) in enumerate(grid):
        x, y = 40 + i%4*276, 148 + i//4*298
        d.rectangle((x, y, x+266, y+287), NAVY)
        d.line((x, y, x+266, y), EDGE, 2)
        label(img, (x+15, y+20), '%02d'%(i+1), 14, SOFT, style='SansMono')
        key, = [v for k, v in FICHAS.items() if match in k]
        im = store(ROOT, key, True).resize((252,252), Image.Resampling.LANCZOS)
        place(img, im, x+134, y+109)
        label(img, (x+134, y+229), name, 23, anchor='mm', style='Sans-Bold')
        label(img, (x+134, y+261), kind, 17, SOFT, 'mm')
    img.save(HERE/'muestra.png')


def fichas():
    names = dict(autocanones='Autocañones', lanzadores='Lanzadores', tubos='Tubos de misiles',
                 mineria='Minería', laseres='Láseres y extracción', cargadores='Cargadores', ojivas='Munición')
    blind = Image.new('RGB', (12*100, 10*100), BG)
    for i, key in enumerate(FICHAS.values()):
        place(blind, store(ROOT, key).resize((100,100), Image.Resampling.LANCZOS), 50+i%12*100, 50+i//12*100)
    ImageOps.grayscale(blind).save(HERE/'sin-nombres.png')
    for group, title in names.items():
        items = [(name, key) for g, name, key in CATALOGO if g == group]
        img = Image.new('RGB', (1200, 84+ceil(len(items)/3)*213), BG)
        label(img, (21, 35), title, 26, style='Sans-Bold')
        label(img, (1177, 35), 'ANTES    /    AHORA      ·      TEXTURAS 1×', 16, GOLD, 'rm', 'SansMono')
        for i, (name, key) in enumerate(items):
            x, y = 400*(i%3), 73+213*(i//3)
            ImageDraw.Draw(img).rectangle((x+6,y,x+393,y+205), NAVY)
            for j, root in enumerate((OLD, ROOT)):
                place(img, store(root, key), x+100+200*j, y+89)
            label(img, (x+200, y+183), name, 14, anchor='mm')
        img.save(HERE/(group+'.png'))


def montajes():
    jobs = json.loads((HERE.parent.parent/'recursos.json').read_text())
    img = Image.new('RGB', (1120, 737), BG)
    label(img, (24, 33), 'Montajes en vuelo', 25, style='Sans-Bold')
    label(img, (1092, 33), 'ANTES    /    AHORA      ·      1× Y 6×', 16, GOLD, 'rm', 'SansMono')
    rows = [(k, j) for k,j in jobs.items() if j['method']=='mount' and j['chassis'] in SEPTIMA and j['old']]
    assert len(rows) == 9
    for i, (path, job) in enumerate(rows):
        x, y = 12 + 219*(i%5), 73 + 329*(i//5)
        ImageDraw.Draw(img).rectangle((x,y,x+210,y+319), NAVY)
        for j, root in enumerate((OLD, ROOT)):
            sprite = Image.open(root/'images'/(path+'.png')).convert('RGBA')
            place(img, sprite, x+57+j*96, y+33)
            place(img, sprite.resize((sprite.width*6, sprite.height*6), Image.Resampling.NEAREST),
                  x+57+j*96, y+177)
        name = job['id'].replace('BSG Industrial Torreta tractora de estiba ', '').replace(' Laser Turret','')
        label(img, (x+105, y+298), name, 14, anchor='mm')
        w, h = sprite.size
        r = max(hypot(abs(u+.5-w/2)+.5, abs(v+.5-h/2)+.5)/2
                for u in range(w) for v in range(h) if sprite.getpixel((u,v))[3] >= 128)
        print(job['id'], round(r, 3))
    img.save(HERE/'montajes.png')


if __name__ == '__main__':
    cover()
    fichas()
    montajes()
