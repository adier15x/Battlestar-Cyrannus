"""Encuadre técnico del arte generado y exportación a píxeles del motor."""
from functools import lru_cache

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

SHEETS = {
    'talon': ['Talon Heavy Cannon Battery'],
    'pilotos': ['Saber Medium Cannon Battery', 'Eradicator Heavy Cannon Battery'],
    'coloniales-medias': ['Claw Medium Cannon Battery', 'Hurricane Medium Cannon Battery',
                          'Falcon Medium Cannon Battery', None],
    'coloniales-pesadas': [None, 'Tempest Heavy Cannon Battery',
                           'Cyclone Heavy Cannon Battery', 'Eagle Heavy Cannon Battery'],
    'cylon-medias': ['Mauler Medium Cannon Battery', 'Biter Medium Cannon Battery',
                     'Shredder Medium Cannon Battery', 'Slicer Medium Cannon Battery'],
    'cylon-pesadas': ['Jugulator Heavy Cannon Battery', 'Blitzer Heavy Cannon Battery',
                      'Crippler Heavy Cannon Battery', None],
    'industriales': ['Mole Industrial Medium Cannon Battery', 'Gutter Industrial Medium Cannon Battery',
                     'Honey Badger Industrial Heavy Cannon Battery', 'Augur Industrial Heavy Cannon Battery'],
    'misiles-coloniales': ['Colonial HD-M50 Thunderbolt Battery', 'Colonial Mangonel Battery',
                           'Colonial Heavy Missile Battery', 'Colonial Trebuchet Battery'],
    'misiles-coloniales-xl': ['Colonial HD-X40(M) Deluge Battery', 'Colonial Pegasus Battery', None, None],
    'misiles-cylon': ['Cylon Medium Support Battery', 'Cylon Punisher Battery',
                      'Cylon Heavy Missile Battery', 'Cylon Eviscerator Battery'],
    'misiles-cylon-xl': [None, 'Cylon Basestar Battery', 'Cylon Saturation XL Battery', None],
}
LOOKUP = {name: (sheet, slot) for sheet, names in SHEETS.items()
          for slot, name in enumerate(names) if name}


@lru_cache(maxsize=24)
def source(repo, name, view):
    path = repo/'docs/arsenal_propio/fuentes'/f'{name}{view}.png'
    if path.exists():
        with Image.open(path) as image:
            return image.convert('RGBA')
    return None


def tile(repo, name, view=''):
    params = LOOKUP.get(name)
    if not params:
        return None
    sheet, slot = params
    image = source(repo, sheet, view)
    if image is None:
        if view:
            return None
        raise FileNotFoundError(f'Falta la lámina original {sheet}')
    cols = min(2, len(SHEETS[sheet]))
    rows = len(SHEETS[sheet])//cols
    col, row = slot % cols, slot//cols
    view = image.crop((col*image.width//cols, row*image.height//rows,
                       (col+1)*image.width//cols, (row+1)*image.height//rows))
    clean = view.getchannel('A').point(lambda a: 0 if a < 20 else a)
    target = clean.getbbox()
    if target is None:
        raise ValueError(f'Celda vacía en {sheet} para {name}')
    view.putalpha(clean)
    return view.crop(target)


def fit_mount(source, size, offset, job):
    """Proyección de cabeza y corona por separado para conservar boca y pivote."""
    out = Image.new('RGBA', size)
    w, h = size
    large = w/26
    target_w = w*(.94 if job['kind'] == 'missile' else .87)
    center = w*.5
    if job['kind'] == 'missile':
        scale = .93*min(w/source.width, h/source.height)
        sprite = source.resize((round(source.width*scale), round(source.height*scale)), Image.Resampling.LANCZOS)
        out.alpha_composite(sprite, (round((w-sprite.width)/2), round((h-sprite.height)/2)))
        return out

    # Centro de la corona inferido a partir de su diámetro máximo, fila a fila.
    mask = source.getchannel('A').point(lambda a: 255 if a >= 128 else 0)
    widths = []
    for y in range(mask.height):
        box = mask.crop((0, y, mask.width, y+1)).getbbox()
        widths.append(box[2]-box[0] if box else 0)
    max_width = max(widths)
    central = [y for y, span in enumerate(widths) if span >= max_width*.986]
    anchor = round(sum(central)/len(central))
    span_below = source.height - anchor
    target_below = min(span_below*target_w/source.width, 13.5*large)
    target_mouth = h*.5 - offset[1]
    split = target_mouth + max(.5, offset[1])
    units = 6
    canvas = Image.new('RGBA', (w*units, h*units))
    px_width = round(target_w*units)
    px_left = round((center-target_w*.5+offset[0])*units)
    # Reserva la mayor parte del voladizo para que la boca se lea sobre el casco.
    neck = next((y for y in range(1, anchor) if widths[y] >= max_width*.52), anchor//2)
    barrel = target_mouth + offset[1]*.65
    cut = round(barrel*units)
    origin = round(target_mouth*units)
    pivot = round(split*units)
    rear = pivot + max(1, round(target_below*units))
    for ya, yb, a, b in [(0, neck, origin, cut), (neck, anchor, cut, pivot),
                         (anchor, source.height, pivot, rear)]:
        part = source.crop((0, ya, source.width, yb))
        part = part.resize((px_width, max(1, b-a)), Image.Resampling.LANCZOS)
        canvas.alpha_composite(part, (px_left, a))
    return canvas.resize(size, Image.Resampling.LANCZOS)


def relief(source):
    # Vista oblicua coherente a partir de la misma silueta y sus materiales.
    # El grosor inferior es metal sombreado extraído de la pieza original.
    source = source.resize((432*source.width//source.height, 432), Image.Resampling.LANCZOS)
    rotated = source.rotate(-26, Image.Resampling.BICUBIC, expand=True)
    projected = rotated.resize((rotated.width, round(rotated.height*.77)), Image.Resampling.LANCZOS)
    skin = projected.filter(ImageFilter.GaussianBlur(1.2))
    material = ImageEnhance.Brightness(skin.convert('RGB')).enhance(.49).convert('RGBA')
    material.putalpha(skin.getchannel('A'))
    art = Image.new('RGBA', (projected.width+8, projected.height+26))
    for z in range(19, 0, -1):
        art.alpha_composite(material, (4, z))
    art.alpha_composite(projected, (4, 0))
    return art.crop(art.getbbox())


def fit_store(source, size, job, oblique=None):
    framed = oblique or relief(source)
    canvas = Image.new('RGBA', size)
    fit = tuple(round(v*.85) for v in size)
    framed.thumbnail(fit, Image.Resampling.LANCZOS)
    canvas.alpha_composite(framed, ((size[0]-framed.width)//2, (size[1]-framed.height)//2))
    if job['premium'] or job['warhead']:
        # Inserto aislado sobre el panel superior. En Shield es redondo, en Hull angular.
        scale = size[0]/360
        cx = size[0]//2
        cy = size[1]//2 + round(22*scale)
        w = round(14*scale)
        h = round(8*scale)
        ink = ImageDraw.Draw(canvas)
        if job['warhead'] == 'shield':
            ink.ellipse((cx-w, cy-h, cx+w, cy+h), fill=(17, 40, 47, 255), outline=(75, 177, 207, 255), width=2)
            ink.line((cx-w//2, cy, cx+w//2, cy), fill=(124, 211, 223, 255), width=2)
        elif job['warhead'] == 'hull':
            ink.polygon([(cx+w, cy), (cx-w//2, cy-h), (cx-w, cy), (cx-w//2, cy+h)],
                        fill=(80, 32, 27, 255), outline=(217, 118, 72, 255), width=2)
        else:
            for sign in (-1, 1):
                dx = sign*round(16*scale)
                ink.line((cx+dx-w//2, cy+h, cx+dx+w//2, cy-h), fill=(33, 44, 48, 255), width=6)
                ink.line((cx+dx-w//2, cy+h-1, cx+dx+w//2, cy-h-1), fill=(169, 146, 108, 255), width=2)
    return canvas
