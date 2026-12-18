"""Encuadre técnico del arte generado y exportación a píxeles del motor."""
from functools import lru_cache

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

from montajes import fit_ballistic, fit_missile, fit_tractor

SHEETS = {
    'pilotos': ['Saber Medium Cannon Battery', None],
    'coloniales-medias': ['Claw Medium Cannon Battery', 'Hurricane Medium Cannon Battery',
                          'Falcon Medium Cannon Battery', None],
    'coloniales-pesadas': ['Talon Heavy Cannon Battery', 'Tempest Heavy Cannon Battery',
                           'Cyclone Heavy Cannon Battery', 'Eagle Heavy Cannon Battery'],
    'cylon-medias': ['Mauler Medium Cannon Battery', 'Biter Medium Cannon Battery',
                     'Shredder Medium Cannon Battery', 'Slicer Medium Cannon Battery'],
    'cylon-pesadas': ['Jugulator Heavy Cannon Battery', 'Blitzer Heavy Cannon Battery',
                      'Crippler Heavy Cannon Battery', 'Eradicator Heavy Cannon Battery'],
    'industriales': ['Mole Industrial Medium Cannon Battery', 'Gutter Industrial Medium Cannon Battery',
                     'Honey Badger Industrial Heavy Cannon Battery', 'Augur Industrial Heavy Cannon Battery'],
    'misiles-coloniales': ['Colonial HD-M50 Thunderbolt Battery', 'Colonial Mangonel Battery',
                           'Colonial Heavy Missile Battery', 'Colonial Trebuchet Battery'],
    'misiles-coloniales-xl': ['Colonial HD-X40(M) Deluge Battery', 'Colonial Pegasus Battery'],
    'misiles-cylon': ['Cylon Medium Support Battery', 'Cylon Punisher Battery',
                      'Cylon Heavy Missile Battery', 'Cylon Eviscerator Battery'],
    'misiles-cylon-xl': ['Cylon Saturation XL Battery', 'Cylon Basestar Battery'],
    'remos': ['BSG Industrial Torreta tractora de estiba Remos'],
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
    if job['kind'] == 'missile':
        return fit_missile(source, size, job)
    if job['kind'] == 'tractor':
        return fit_tractor(source, size)
    return fit_ballistic(source, size, offset, job)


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


def recoil_braces(source, faction):
    """Añade dos guías completas con ménsulas al original antes de proyectarlo."""
    source = source.copy()
    w, h = source.size
    shade = (33, 37, 44, 255)
    steel = (143, 156, 172, 255) if faction == 'Cylon' else (126, 126, 127, 255)
    highlight = (194, 207, 219, 255) if faction == 'Cylon' else (188, 181, 166, 255)
    ink = ImageDraw.Draw(source)
    for left in (.255, .636):
        x1, x2 = round(w*left), round(w*(left+.108))
        y1, y2 = round(h*.436), round(h*.771)
        width = x2-x1
        bevel = max(2, round(width*.18))
        inset = max(2, round(width*.21))
        ink.polygon([(x1+bevel,y1),(x2-bevel,y1),(x2,y1+bevel),
                     (x2,y2-bevel),(x2-bevel,y2),(x1+bevel,y2),
                     (x1,y2-bevel),(x1,y1+bevel)], fill=shade)
        ink.rounded_rectangle((x1+inset,y1+round(h*.047),x2-inset,y2-round(h*.056)),
                              radius=bevel, fill=steel, outline=highlight, width=max(1,bevel//3))
        for y in (y1+round(h*.018), y2-round(h*.044)):
            ink.rounded_rectangle((x1+bevel,y,x2-bevel,y+round(h*.032)),
                                  radius=bevel//2, fill=steel, outline=highlight, width=max(1,bevel//3))
        for step in (.22, .47, .72):
            y = round(y1+(y2-y1)*step)
            ink.line((x1+inset,y,x2-inset,y), fill=shade, width=max(1,bevel//2))
    return source


def fit_store(source, size, job, oblique=None):
    if job['premium']:
        source = recoil_braces(source, job['faction'])
    framed = oblique if oblique and not job['premium'] else relief(source)
    canvas = Image.new('RGBA', size)
    fit = tuple(round(v*.85) for v in size)
    framed.thumbnail(fit, Image.Resampling.LANCZOS)
    canvas.alpha_composite(framed, ((size[0]-framed.width)//2, (size[1]-framed.height)//2))
    if job['warhead']:
        # Inserto aislado sobre el panel superior. En Shield es redondo, en Hull angular.
        scale = size[0]/360
        cx = size[0]//2
        cy = size[1]//2 + round(54*scale)
        w = round(14*scale)
        h = round(8*scale)
        ink = ImageDraw.Draw(canvas)
        if job['warhead'] == 'shield':
            ink.ellipse((cx-w, cy-h, cx+w, cy+h), fill=(17, 40, 47, 255), outline=(75, 177, 207, 255), width=2)
            ink.line((cx-w//2, cy, cx+w//2, cy), fill=(124, 211, 223, 255), width=2)
        elif job['warhead'] == 'hull':
            ink.polygon([(cx+w, cy), (cx-w//2, cy-h), (cx-w, cy), (cx-w//2, cy+h)],
                        fill=(80, 32, 27, 255), outline=(217, 118, 72, 255), width=2)
    return canvas
