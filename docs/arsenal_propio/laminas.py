"""Lámina estática de montajes, miniaturas y huella del sprite original."""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from preparar import REPO

SAMPLES = [
    ('Saber Medium Cannon Battery', 'Saber · colonial'),
    ('Talon Heavy Cannon Battery', 'Talon · colonial'),
    ('Mauler Medium Cannon Battery', 'Mauler · Cylon'),
    ('Eradicator Heavy Cannon Battery', 'Eradicator · Cylon'),
    ('Colonial HD-M50 Thunderbolt Battery (Shield)', 'Thunderbolt · Shield'),
    ('Cylon Punisher Battery (Hull)', 'Punisher · Hull'),
    ('Mole Industrial Medium Cannon Battery', 'Mole · industrial'),
    ('BSG Industrial Torreta tractora de estiba Remos', 'Remos · industrial'),
]


def paste(out, path, center, scale=1, bound=None):
    im = Image.open(path).convert('RGBA')
    if bound:
        im.thumbnail(bound, Image.Resampling.LANCZOS)
    if scale != 1:
        im = im.resize((im.width*scale, im.height*scale), Image.Resampling.NEAREST)
    out.paste(im, (center[0]-im.width//2, center[1]-im.height//2), im)


def make(repo, game, output):
    jobs = json.loads((repo/'docs/arsenal_propio/recursos.json').read_text())
    remos = repo/'images/outfit/cyrannus_expansion/industrial_remos@2x.png'
    face = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    title = ImageFont.truetype(face, 26)
    small = ImageFont.truetype(face, 13)
    medium = ImageFont.truetype(face, 15)
    canvas = Image.new('RGB', (957, 590), (21, 27, 35))
    d = ImageDraw.Draw(canvas)
    d.text((19, 15), 'Montajes del arsenal de Cyrannus', fill=(244, 247, 251), font=title)
    d.text((20, 50), 'Lámina estática · comparación de archivos, sin captura de vuelo',
           fill=(166, 183, 203), font=small)
    for index, (item, label) in enumerate(SAMPLES):
        x, y = 18+232*(index%4), 79+251*(index//4)
        d.rounded_rectangle((x, y, x+219, y+237), radius=7, fill=(37, 47, 61))
        d.text((x+12, y+12), label, fill=(231, 237, 245), font=medium)
        route, mount = next((r, j) for r, j in jobs.items() if j['method']=='mount'
                            and item in {j['id'], j['chassis']+' (Hull)', j['chassis']+' (Shield)'})
        store = next((repo/'images'/f'{r}@2x.png' for r, j in jobs.items()
                      if j['method']=='store' and j['id']==item), remos)
        paste(canvas, store, (x+107, y+83), bound=(109, 109))
        d.rectangle((x+9, y+137, x+207, y+207), fill=(19, 24, 31))
        d.rectangle((x+110, y+137, x+207, y+207), fill=(109, 119, 124))
        active = repo/'images'/f'{route}.png'
        past = game/'images'/f"{mount['old']}.png"
        paste(canvas, past, (x+23, y+172))
        paste(canvas, active, (x+63, y+172))
        # Agranda únicamente la huella visible y deja el archivo a tamaño completo en la franja contigua.
        img = Image.open(active).convert('RGBA')
        img = img.crop(img.getbbox())
        img = img.resize((img.width*2, img.height*2), Image.Resampling.NEAREST)
        canvas.paste(img, (x+160-img.width//2, y+172-img.height//2), img)
        d.text((x+11, y+215), 'Base 1× · nuevo 1× y 2×', fill=(176, 190, 207), font=small)
    canvas.save(output, quality=94)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--juego', type=Path, required=True)
    parser.add_argument('--salida', type=Path, required=True)
    p = parser.parse_args()
    make(REPO, p.juego, p.salida)
