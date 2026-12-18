"""Perfiles de vuelo a la resolución nativa del motor, con el eje hacia arriba."""
from dataclasses import dataclass

from PIL import Image, ImageDraw


@dataclass(frozen=True)
class Profile:
    width: int
    rear: int
    shoulders: float
    tail: float


# Anchura y voladizo posterior en píxeles de la textura a 1×.
# Los dos últimos valores modulan la anchura del mantelete y del conjunto posterior.
BALLISTIC = {
    'Saber': Profile(17, 11, .92, .88),
    'Claw': Profile(19, 11, 1.00, .75),
    'Hurricane': Profile(19, 14, .88, .89),
    'Falcon': Profile(16, 15, .82, .75),
    'Talon': Profile(24, 16, .95, .86),
    'Tempest': Profile(24, 17, .81, 1.00),
    'Cyclone': Profile(24, 14, 1.04, .88),
    'Eagle': Profile(23, 18, .89, .72),
    'Mauler': Profile(19, 10, .95, .88),
    'Biter': Profile(19, 12, 1.00, .70),
    'Shredder': Profile(18, 13, .87, .97),
    'Slicer': Profile(16, 15, .76, .74),
    'Eradicator': Profile(25, 16, 1.00, .84),
    'Jugulator': Profile(24, 17, .86, .99),
    'Blitzer': Profile(23, 17, 1.02, .71),
    'Crippler': Profile(22, 18, .87, .81),
    'Mole': Profile(18, 10, 1.00, .95),
    'Gutter': Profile(19, 13, .89, .81),
    'Honey': Profile(24, 16, 1.00, .82),
    'Augur': Profile(22, 18, .85, .95),
}

# Diferencia de puerta, volumen y proporciones a 1× por instalación. La abertura
# permanece en el pivote, incluso cuando hay varias celdas de almacenamiento.
MISSILES = {
    'Colonial HD-M50 Thunderbolt Battery': (11, 12, 4.5),
    'Colonial Mangonel Battery': (14, 11, 4.5),
    'Colonial Heavy Missile Battery': (14, 13, 5.3),
    'Colonial Trebuchet Battery': (14, 15, 5.3),
    'Colonial HD-X40(M) Deluge Battery': (15, 14, 5.7),
    'Colonial Pegasus Battery': (11, 15, 4.8),
    'Cylon Medium Support Battery': (12, 10, 4.5),
    'Cylon Punisher Battery': (12, 14, 4.8),
    'Cylon Heavy Missile Battery': (12, 15, 5.3),
    'Cylon Eviscerator Battery': (14, 12, 5.3),
    'Cylon Saturation XL Battery': (15, 13, 5.7),
    'Cylon Basestar Battery': (13, 15, 5.7),
}

LASER_SIZES = {
    'hardpoint/r2 laser turret': (7, 40),
    'hardpoint/quad blaster turret': (14, 40),
}
LASER_HOUSINGS = {
    'BC Cylon Dual Laser Turret': (2.72, 4.7, 1.75),
    'G2Dual Laser Turret': (2.06, 7.0, 1.95),
    'R2 Laser Turret': (2.10, 4.4, 1.45),
    'R2Dual Laser Turret': (2.46, 6.1, 1.45),
    'R2Heavy Laser Turret': (2.80, 7.1, 2.05),
    'R4Dual Turbolaser Turret': (4.95, 7.1, 1.65),
}

SUBPIXELS = 8


def polygon(image, points, fill, scale):
    ImageDraw.Draw(image).polygon([(round(x*scale), round(y*scale)) for x, y in points], fill=fill)


def aperture(image, at, width, depth, scale, faceted, metal):
    """Cabezal único con borde iluminado y una cavidad oscura, visto desde arriba."""
    x, y = at
    rx, ry = width/2, depth/2
    outline = [(x-rx*.65, y-ry), (x+rx*.65, y-ry), (x+rx, y-ry*.58),
               (x+rx, y+ry*.64), (x+rx*.66, y+ry), (x-rx*.66, y+ry),
               (x-rx, y+ry*.64), (x-rx, y-ry*.58)]
    ink = ImageDraw.Draw(image)
    dark = (16, 19, 24, 255)
    if faceted:
        polygon(image, outline, metal, scale)
        polygon(image, [(x+(u-x)*.67, y+(v-y)*.66) for u, v in outline], dark, scale)
    else:
        for f, color in [(1, metal), (.72, dark)]:
            ink.ellipse(tuple(round(v*scale) for v in (x-rx*f, y-ry*f, x+rx*f, y+ry*f)), fill=color)


def shaped_strip(image, source, y1, y2, widths, x):
    """Muestrea una banda de píxeles sin introducir juntas entre bandas."""
    strip = source.resize((source.width, y2-y1), Image.Resampling.LANCZOS)
    left, right = widths
    for i in range(strip.height):
        width = round(left+(right-left)*(i+.5)/strip.height)
        row = strip.crop((0, i, strip.width, i+1)).resize((width, 1), Image.Resampling.LANCZOS)
        image.alpha_composite(row, (round(x-width/2), y1+i))


def fit_ballistic(source, size, offset, job):
    scale = round(size[0]/26) * SUBPIXELS
    w, h = size
    pivot = h/2
    x, mouth = w/2+offset[0], pivot-offset[1]
    profile = BALLISTIC[job['chassis'].split()[0]]
    heavy = job['heavy']
    mask = source.getchannel('A').point(lambda a: 255 if a >= 128 else 0)
    widths = []
    for row in range(mask.height):
        box = mask.crop((0, row, mask.width, row+1)).getbbox()
        widths.append(box[2]-box[0] if box else 0)
    max_width = max(widths)
    central = [y for y, span in enumerate(widths) if span >= max_width*.986]
    anchor = min(source.height-1, max(2, round(sum(central)/len(central))))
    neck = next((y for y in range(1, anchor) if widths[y] >= max_width*.54), anchor//2)
    span = SUBPIXELS * profile.width * w/26
    middle = (mouth + .67*offset[1])*SUBPIXELS
    head = mouth*SUBPIXELS + (1.1*scale if heavy else 0)
    belly = pivot*SUBPIXELS
    tail = belly + profile.rear*scale
    out = Image.new('RGBA', (w*SUBPIXELS, h*SUBPIXELS))
    # Deja los dos componentes laterales detrás de la boca central en las pesadas.
    for a, b, y1, y2, widths in [
        (0, neck, head, middle, (span*.88, span*.93*profile.shoulders)),
        (neck, anchor, middle, belly, (span*.93*profile.shoulders, span)),
        (anchor, source.height, belly, tail, (span, span*profile.tail)),
    ]:
        piece = source.crop((0, a, source.width, b))
        shaped_strip(out, piece, round(y1), round(y2), widths, x*SUBPIXELS)
    if heavy:
        factor = scale/SUBPIXELS
        metal = (156, 153, 148, 255) if job['faction'] != 'Cylon' else (182, 188, 201, 255)
        aperture(out, (x/factor, mouth/factor+.75), 4.7, 2.7, scale, job['faction'] != 'Cylon', metal)
    return out.resize(size, Image.Resampling.LANCZOS)


def fit_missile(source, size, job):
    w, h = size
    factor = w/15
    scale = round(factor*SUBPIXELS)
    width, height, well = MISSILES[job['chassis']]
    out = Image.new('RGBA', (w*SUBPIXELS, h*SUBPIXELS))
    asset = source.resize((width*scale, height*scale), Image.Resampling.LANCZOS)
    out.alpha_composite(asset, (round((out.width-asset.width)/2), round((out.height-asset.height)/2)))
    # La boca a alto contraste se compone en coordenadas del motor, no en la
    # posición aproximada de la que aparece en el original de alta resolución.
    colonial = job['faction'] == 'Colonial'
    metal = (157, 159, 165, 255) if colonial else (173, 186, 203, 255)
    aperture(out, (7.5, 7.5), well, well, scale, colonial, metal)
    return out.resize(size, Image.Resampling.LANCZOS)


def fit_tractor(source, size):
    w, h = size
    out = Image.new('RGBA', (w*SUBPIXELS, h*SUBPIXELS))
    # El borde delantero del aro coincide con el offset de 4 unidades.
    f = w/16
    source = source.transpose(Image.Transpose.ROTATE_180)
    art = source.resize((round(14*f*SUBPIXELS), round(17*f*SUBPIXELS)), Image.Resampling.LANCZOS)
    out.alpha_composite(art, (round(f*SUBPIXELS), round(1.5*f*SUBPIXELS)))
    return out.resize(size, Image.Resampling.LANCZOS)



def mining(size, offset, job):
    """Herramienta cenital con un solo cabezal, dos tipos de bastidor."""
    w, h = size
    s = SUBPIXELS
    out = Image.new('RGBA', (s*w, s*h))
    x, y = w/2+offset[0], h/2-offset[1]
    center = w/2
    cylon = job['faction'] == 'Cylon'
    steel = (157, 170, 186, 255) if cylon else (139, 149, 158, 255)
    recess = (40, 47, 58, 255)
    inset = (141, 60, 64, 255) if cylon else (197, 153, 68, 255)
    light = (229, 126, 128, 255) if cylon else (144, 222, 234, 255)
    draw = ImageDraw.Draw(out)

    for sign in (-1, 1):
        if cylon:
            rail = [(2.15, 5), (3.42, 5.9), (4.9, 11), (4.7, 14.5),
                    (2.5, 18.3), (1.9, 16.7), (3.18, 12.5), (2.89, 9.4)]
        else:
            rail = [(1.9, 6), (4.9, 6), (5.3, 8.0), (5.3, 17.5),
                    (3.7, 18.4), (3.68, 9.2), (1.9, 8.3)]
        polygon(out, [(center+sign*d, y+v) for d, v in rail], recess, s)
        polygon(out, [(center+sign*d*.91, y+v-.45) for d, v in rail], steel, s)
        foot = 3.75 if cylon else 4.45
        draw.line(tuple(round(v*s) for v in (center+sign*foot, y+10.5, center+sign*foot, y+13.8)),
                  fill=inset, width=round(s*.85))

    polygon(out, [(x-1.14, y+2.1), (x+1.14, y+2.1), (center+1.6, y+11.2),
                  (center+1.55, y+17.9), (center-1.7, y+17.9), (center-1.55, y+11.2)], recess, s)
    draw.line(tuple(round(v*s) for v in (x, y+4.5, center, y+15.3)), fill=steel, width=round(s*.85))
    aperture(out, (x, y+.9), 3.6, 2.9, s, not cylon, steel)
    draw.line(tuple(round(v*s) for v in (x-.65, y+.8, x+.65, y+.8)),
              fill=light, width=round(s*.5))
    return out.resize(size, Image.Resampling.LANCZOS)


def laser(size, offset, job):
    w, h = size
    s = SUBPIXELS
    out = Image.new('RGBA', (s*w, s*h))
    center, pivot = w/2, h/2
    y = pivot-offset[1]
    name = job['chassis']
    cylon = job['faction'] == 'Cylon'
    dual = 'Dual' in name
    large = name.startswith('R4')
    color = (148, 156, 169, 255) if cylon else (125, 137, 145, 255)
    shadow = (38, 44, 51, 255)
    metal = (190, 201, 210, 255)
    lamp = (100, 191, 130, 255) if name.startswith('G2') else (204, 69, 65, 255)
    # Cinco láseres de 7 px y el R4 de 14 px comparten el mismo eje físico.
    # El R4 conserva el ancho del lienzo, con laterales abiertos y un núcleo estrecho.
    half, rear, flank = LASER_HOUSINGS[name]
    barrel = .66 if dual else .87
    driver = 2.55 if large else (1.82 if cylon else 1.76)
    rail = .54 if large else .38
    polygon(out, [(center-1.4, pivot-6.4), (center+1.4, pivot-6.4), (center+half, pivot-flank),
                  (center+half*.91, pivot+rear-1.2), (center+1.4, pivot+rear),
                  (center-1.4, pivot+rear), (center-half*.91, pivot+rear-1.2),
                  (center-half, pivot-flank)], shadow, s)
    for sign in (-1, 1):
        path = [(1.25, -5.7), (half-.15, -flank), (half-.19, rear-1.9),
                (1.38, rear-.4), (1.45, 2.9), (1.83, -.2)]
        polygon(out, [(center+sign*x, pivot+d) for x, d in path], color, s)
        if dual:
            # Guías gemelas separadas que convergen en la misma óptica.
            polygon(out, [(center+sign*.92, y+1.75), (center+sign*(driver+rail), y+5.2),
                          (center+sign*(driver+rail), pivot+2.5),
                          (center+sign*(driver-rail), pivot+.75),
                          (center+sign*(driver-rail), y+6.0)], color, s)
    polygon(out, [(center-barrel*.85, y+.6), (center+barrel*.85, y+.6),
                  (center+barrel, pivot+4.4), (center-barrel, pivot+4.4)], metal, s)
    ink = ImageDraw.Draw(out)
    ink.line(tuple(round(v*s) for v in (center, y+4.5, center, pivot-3.1)),
             fill=shadow, width=round(s*.46))
    aperture(out, (center, y+.68), 3.7 if large else 2.7, 2.15, s, not cylon, metal)
    ink.line(tuple(round(v*s) for v in (center-.48, y+.7, center+.48, y+.7)), fill=lamp, width=3)
    return out.resize(size, Image.Resampling.LANCZOS)
