"""Proyección de las piezas del taller a los puertos de Endless Sky 0.11.4."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

# Maestro, lienzo 1×, ancho y largo del metal, cota superior y origen físico.
MODELOS = {
    'Falcon Medium Cannon Battery': ('falcon', (26,58), 19,26,21,8),
    'Jugulator Heavy Cannon Battery': ('jugulator', (26,58), 23,27,21,8),
    'Honey Badger Industrial Heavy Cannon Battery': ('honey', (26,58), 23,25,21,8),
    'Gutter Industrial Medium Cannon Battery': ('gutter', (26,58), 19,24,21,8),
    'G2Dual Laser Turret': ('g2dual', (18,40), 16,28,2,18),
    'Colonial HD-M50 Thunderbolt Battery': ('thunderbolt', (22,28), 19,25,1,0),
    'Cylon Punisher Battery': ('punisher', (22,30), 19,27,1,0),
    'Claw Medium Cannon Battery': ('claw', (26,58), 19,26,21,8),
    'Biter Medium Cannon Battery': ('biter', (26,58), 18,26,21,8),
    'Tempest Heavy Cannon Battery': ('tempest', (26,58), 23,25,21,8),
    'Crippler Heavy Cannon Battery': ('crippler', (26,58), 22,25,21,8),
    'Augur Industrial Heavy Cannon Battery': ('augur', (26,58), 23,26,21,8),
    'Hurricane Medium Cannon Battery': ('hurricane', (26,58), 19,25,21,8),
    'Eagle Heavy Cannon Battery': ('eagle', (26,58), 22,26,21,8),
    'Slicer Medium Cannon Battery': ('slicer', (26,58), 18,27,21,8),
    'Blitzer Heavy Cannon Battery': ('blitzer', (26,58), 23,25,21,8),
    'Mole Industrial Medium Cannon Battery': ('mole', (26,58), 18,25,21,8),
    'Saber Medium Cannon Battery': ('saber', (26,58), 18,25,21,8),
    'Talon Heavy Cannon Battery': ('talon', (26,58), 23,25,21,8),
    'Cyclone Heavy Cannon Battery': ('cyclone', (26,58), 23,25,21,8),
    'Mauler Medium Cannon Battery': ('mauler', (26,58), 19,25,21,8),
    'Shredder Medium Cannon Battery': ('shredder', (26,58), 19,26,21,8),
    'Eradicator Heavy Cannon Battery': ('eradicator', (26,58), 23,26,21,8),
    'Colonial Mangonel Battery': ('mangonel', (26,20), 23,16,2,0),
    'Colonial Heavy Missile Battery': ('heavy-colonial', (26,26), 22,22,2,0),
    'Colonial Trebuchet Battery': ('trebuchet', (22,30), 18,26,2,0),
    'Cylon Medium Support Battery': ('support', (26,26), 22,21,2,0),
    'Cylon Heavy Missile Battery': ('heavy-cylon', (22,30), 18,26,2,0),
    'Cylon Eviscerator Battery': ('eviscerator', (22,30), 19,26,2,0),
    'Colonial HD-X40(M) Deluge Battery': ('deluge', (28,34), 24,30,2,0),
    'Colonial Pegasus Battery': ('pegasus', (32,34), 28,30,2,0),
    'Cylon Saturation XL Battery': ('saturation', (30,34), 26,30,2,0),
    'Cylon Basestar Battery': ('basestar', (32,36), 28,32,2,0),
    'BC Cylon Dual Laser Turret': ('bc_cylon_dual_laser_turret', (20,40), 16,29,2,18),
    'R2 Laser Turret': ('r2_laser_turret', (16,40), 12,26,2,18),
    'R2Dual Laser Turret': ('r2dual_laser_turret', (18,40), 15,28,2,18),
    'R2Heavy Laser Turret': ('r2heavy_laser_turret', (20,40), 17,29,2,18),
    'R4Dual Turbolaser Turret': ('r4dual_turbolaser_turret', (14,40), 9,22,2,18),
    'BC col Mining Laser Turret': ('bc_col_mining_laser_turret', (20,30), 15,22,5,10),
    'BC cyl Mining Laser Turret': ('bc_cyl_mining_laser_turret', (20,30), 15,22,5,10),
    'BSG Industrial Torreta tractora de estiba Remos': ('remos', (20,28), 16,20,6,8),
    'Undertow Extraction Turret': ('undertow_extraction_turret', (26,30), 20,26,2,0),
}


def fotogramas(nombre):
    w,h = MODELOS[nombre][1]
    return [dict(retina=k==2, index=0, suffix=s, size=(w*k,h*k))
            for k,s in [(1,''),(2,'@2x')]]


def planta(nombre, size, offset):
    key, (w,h), ancho, largo, frente, salida = MODELOS[nombre]
    lateral = 1 if 'Mining' in nombre else 0
    if tuple(offset) != (lateral, salida) or size not in [(w,h),(2*w,2*h)]:
        raise ValueError('Revisar el puerto de '+nombre)
    # El encuadre de la cámara es común, el ajuste mecánico se hace por chasis.
    n = 8
    with Image.open(Path(__file__).parent/'plantas'/(key+'.png')) as master:
        a = master.convert('RGBA')
    a = a.crop(a.getbbox()).resize((ancho*n,largo*n),Image.Resampling.LANCZOS)
    alpha = a.getchannel('A')
    rgb = ImageEnhance.Contrast(a.convert('RGB')).enhance(1.09)
    rgb = ImageEnhance.Color(rgb).enhance(1.25)
    rgb = rgb.filter(ImageFilter.UnsharpMask(radius=5, percent=55, threshold=6))
    rgb.putalpha(alpha)
    layer = Image.new('RGBA',(w*n,h*n))
    layer.alpha_composite(rgb,((w-ancho)*n//2 + lateral*n, frente*n))
    # Bisel exterior oscuro y sombra corta bajo la culata.
    mask = layer.getchannel('A')
    base = Image.new('RGBA',layer.size)
    sombra = Image.new('RGBA',layer.size,(12,10,15))
    sombra.putalpha(mask.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(6)).point(lambda a: .76*a))
    base.alpha_composite(sombra,(3,5))
    borde = Image.new('RGBA',layer.size,(16,17,24))
    borde.putalpha(mask.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1)))
    base.alpha_composite(borde)
    base.alpha_composite(layer)
    d = ImageDraw.Draw(base)
    x,y = w*n//2+lateral*n, int((h/2-salida)*n)
    if salida == 0 and nombre.endswith('Battery'):
        # Los misiles nacen en el centro. La compuerta ocupa ese punto.
        for r, shade in [(2.54,'#151925'),(2.05,'#c7d5db'),(1.66,'#080e1c')]:
            r = round(n*r)
            d.rounded_rectangle((x-r,y-r,x+r-1,y+r-1), radius=r if nombre.startswith('Cylon') else 4,fill=shade)
    elif nombre.startswith('Undertow'):
        for r, color in [(2.4,'#14202b'),(1.83,'#de5922'),(1.06,'#ffda89')]:
            r = round(n*r)
            d.ellipse((x-r,y-r,x+r-1,y+r-1), fill=color)
    elif 'Mining' in nombre or key == 'remos':
        d.rectangle((x-10,y-2,x+9,y+6),fill='#5de9ff')
    elif 'Dual' in nombre and key != 'g2dual':
        d.rectangle((x-13,y,x+12,y+6),fill='#692628')
        d.rectangle((x-6,y,x+5,y+4),fill='#ff754d')
    elif key == 'g2dual':
        # Puente óptico entre los dos emisores.
        d.rectangle((x-13,y-3,x+12,y+8),fill='#2fea89')
    else:
        d.rectangle((x-10,y-3,x+9,y+10),fill='#0b101d')
    out = base.resize(size,Image.Resampling.LANCZOS)
    out.paste((0,0,0,0),(0,0,*size),out.getchannel('A').point(lambda a: 255 if a<=4 else 0))
    return out
