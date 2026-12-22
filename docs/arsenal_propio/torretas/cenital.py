"""Dibujo cenital en coordenadas de la textura 1x, independiente de la cámara de tienda."""
from PIL import Image, ImageDraw
if __package__:
    from .octava.piezas import CARABINA, TORRE, undertow
    from .septima.piezas import SEPTIMA, FICHAS, vuelo as vuelo_final
else:  # Láminas de las primeras series ejecutadas como scripts.
    from octava.piezas import CARABINA, TORRE, undertow
    from septima.piezas import SEPTIMA, FICHAS, vuelo as vuelo_final

PILOTOS = {'Falcon Medium Cannon Battery': 'falcon',
           'Jugulator Heavy Cannon Battery': 'jugulator',
           'Honey Badger Industrial Heavy Cannon Battery': 'honey'}


SEGUNDA = {'Claw Medium Cannon Battery': 'claw',
           'Tempest Heavy Cannon Battery': 'tempest',
           'Biter Medium Cannon Battery': 'biter',
           'Crippler Heavy Cannon Battery': 'crippler',
           'Augur Industrial Heavy Cannon Battery': 'augur'}
TERCERA = {'Hurricane Medium Cannon Battery': 'hurricane',
           'Eagle Heavy Cannon Battery': 'eagle',
           'Slicer Medium Cannon Battery': 'slicer',
           'Blitzer Heavy Cannon Battery': 'blitzer',
           'Mole Industrial Medium Cannon Battery': 'mole'}
CUARTA = {'Saber Medium Cannon Battery': 'saber',
          'Talon Heavy Cannon Battery': 'talon',
          'Cyclone Heavy Cannon Battery': 'cyclone',
          'Mauler Medium Cannon Battery': 'mauler',
          'Shredder Medium Cannon Battery': 'shredder',
          'Eradicator Heavy Cannon Battery': 'eradicator',
          'Gutter Industrial Medium Cannon Battery': 'gutter',
          'Colonial HD-M50 Thunderbolt Battery': 'thunderbolt',
          'Colonial Mangonel Battery': 'mangonel',
          'Cylon Punisher Battery': 'punisher'}
QUINTA = {'Colonial Heavy Missile Battery': 'heavy-colonial',
          'Colonial Trebuchet Battery': 'trebuchet',
          'Cylon Medium Support Battery': 'support',
          'Cylon Heavy Missile Battery': 'heavy-cylon',
          'Cylon Eviscerator Battery': 'eviscerator'}
SEXTA = {'Colonial HD-X40(M) Deluge Battery': 'deluge',
         'Colonial Pegasus Battery': 'pegasus',
         'Cylon Saturation XL Battery': 'saturation',
         'Cylon Basestar Battery': 'basestar'}
CHASIS = {**PILOTOS, **SEGUNDA, **TERCERA, **CUARTA, **QUINTA, **SEXTA, **SEPTIMA, CARABINA: 'carabina'}


def cuarta(modelo, placa, rect):
    ink, steel, pale = '#0a0d18', '#526580', '#fff4db'
    red, silver, hot = '#b92523', '#f2f8ff', '#ff261c'
    if modelo == 'saber':
        rect(ink, 10,21,6,4)
        rect(steel, 10.6,22,4.8,2.4)
        rect(silver, 11.5,22,2,2.4)
        rect(red, 11,25,4,1.3)
        placa(ink, 0,29, 6,29, 8,31, 8,39, 6,41, 0,41)
        placa(pale, 3,30, 6,30, 7,32, 7,38, 3,38)
        for x in (6,16):
            rect(red, x,32,4,2)
        rect(steel, 10,29,6,11)
        rect(pale, 11,29,4,7)
        rect(ink, 3,35,8,6)
        rect(pale, 4,36,6,4)
        rect(red, 4,37,6,1.4)
    elif modelo == 'talon':
        rect(pale, 10,22,6,3)
        rect(red, 10,22,6,1)
        rect(ink, 12,21,2,2)
        placa(ink, 0,29, 6,29, 6,26, 11,31, 12,39, 10,43, 0,42)
        placa(pale, 6,28, 10,32, 11,39, 8,42, 5,40)
        placa(red, 6,34, 10,32, 10,34, 6,36)
        placa(steel, 0,29, 4,30, 4,39, 0,41)
        rect(pale, 10,31,6,7)
        rect(red, 10,36,6,2)
    elif modelo == 'cyclone':
        rect(ink, 9,21,8,10)
        for x in (10,14):
            rect(silver, x,22,2,8)
        rect(red, 9,24,8,1.5)
        rect(steel, 9,28,8,1.25)
        placa(ink, 0,31, 8,29, 11,30, 12,34, 12,40, 9,44, 5,43, 0,45)
        placa(pale, 5,31, 9,30, 11,34, 11,40, 8,43, 5,41)
        for x in (2,18):
            rect(red, x,36,6,2)
        rect(steel, 9,31,8,12)
        rect(pale, 10,32,6,10)
        for y in (36,38,40):
            rect(ink, 11,y,4,1)
    elif modelo == 'mauler':
        rect(hot, 10.5,25,5,1.3)
        placa(ink, 0,29, 6,29, 10,33, 10,38, 7,41, 0,43)
        placa(steel, 2,30, 7,31, 9,35, 8,39, 4,41, 0,42)
        placa(silver, 3,30, 7,32, 9,36, 6,40, 6,36)
        placa(hot, 0,34, 3,37, 2,39, 0,41)
        rect(silver, 12,29,2,5)
    elif modelo == 'shredder':
        rect(ink, 10,22,6,9)
        for x in (10.6,13.9):
            rect(silver, x,23,1.55,7)
        rect(hot, 12,24,2,4)
        placa(ink, 0,30, 4,29, 10,33, 8,36, 9,40, 6,43, 0,44)
        for j in range(3):
            y=29+3.5*j
            placa(silver, 2,y, 7-j,y+2, 10-j,y+6, 5-j,y+4)
        placa(hot, 2,32, 4,36, 4,40, 2,38)
        placa(steel, 0,29, 2,34, 1,42, 0,43)
        rect(silver, 12,31,2,8)
    elif modelo == 'eradicator':
        rect(ink, 9,21,8,5)
        rect(silver, 10,22,6,3)
        rect(steel, 12,22,2,3)
        rect(hot, 10,25,6,1.5)
        placa(ink, 0,29, 5,29, 6,25, 11,31, 12,39, 9,43, 4,42, 0,45)
        placa(steel, 3,30, 6,27, 10,32, 11,39, 7,42, 3,40)
        placa(silver, 6,27, 10,33, 10,40, 7,37)
        placa(hot, 4,32, 7,35, 8,40, 4,38)
        placa(silver, 0,29, 2,32, 2,40, 0,43)
        for y in (34,37):
            rect(ink, 11,y,4,1)
    elif modelo == 'gutter':
        yellow = '#ffcf28'
        rect(yellow, 10,24,6,2)
        placa(ink, 0,29, 4,28, 9,30, 10,36, 8,41, 0,44)
        placa(yellow, 5,28, 8,31, 9,36, 6,41, 2,42, 6,37)
        placa(ink, 6,33, 9,35, 9,37, 6,35)
        for x in (8,16):
            rect('#ffaa40', x,29,2,10)
        rect(yellow, 8,28,10,2)
        rect(silver, 12,30,2,10)
    else:
        raise ValueError(modelo)


def lanzador(modelo):
    """Media silueta más el eje. El píxel central (7, 7) es la salida de los tres modelos."""
    paleta = {'.': (0,0,0,0), 'x': '#090e19', 'g': '#41506a', 'm': '#97a6bf',
              'b': '#fff1dc', 's': '#f5faff', 'r': '#c42a26', 'R': '#ff2317'}
    trazos = {
        # Misiles gemelos por delante de las abrazaderas, aletas rojas en la cola.
        'thunderbolt': [
            '....x...', '...xsx..', '...xbx..', '..xmbbx.', '..xgggx.',
            '..xmbbx.', '..xsbbxg', '.xxsbbxx', '.xbbbbxg', 'xrrbbxxs',
            'xbbbbxxb', 'xgbrrgxg', '.xxggxxg', '..xmmxxx', '..xxxx..'],
        # Bocas frontales alternadas en dos contenedores articulados.
        'mangonel': [
            '........', '.xxxxx..', 'xbbbbbx.', 'xgxgxgxx', 'xbmbmbxs',
            'xgxgxgxg', 'xsssssxm', 'xgggggxx', 'xbbbbbxg', 'xrrrrrxm',
            'xbbbbbxg', 'xgggggxg', '.xxmxxxx', '...xxx..', '........'],
        # Espina plateada entre dos pinzas curvas con una línea de luz interior.
        'punisher': [
            '.......x', '......xs', '..x...xs', '..mx.xms', '.xsx.xgs',
            '.xsxxxms', 'xmsRxxss', 'xmsRxxgx', 'xmsRxxms', 'xmsRxxss',
            'xgsRxxgg', '.xsxxmsg', '.xmx.gxx', '.xx..xx.', '.x......'],
        # Dos contenedores paralelos, morros anchos y una sola articulación.
        'heavy-colonial': [
            '...x....', '..xbx...', '.xbbbx..', '.xmbbx..', 'xgggggx.',
            'xrrrrrxg', 'xbbbbbxm', 'xbmsmbxx', 'xbgggbxs', 'xbgggbxm',
            'xbbbbbxg', 'xrrrrrxg', 'xmmmmmxm', '.xxxxxgx', '....xxxx'],
        # Proa de asedio, brazos elevadores y estabilizadores de cola.
        'trebuchet': [
            '.......x', '......xr', '.....xbb', '.....xbb', '....xmbb',
            '..xxxggg', '..xrbmbb', '..xbbmbx', '..xmbmbb', '..xgbmgg',
            '..xgbmbb', '.xxrbmrr', 'xrrrxmmg', 'xxx.xggg', '.....xxx'],
        # Tres puntas escalonadas sobre un ala delta.
        'support': [
            '.......x', '......xs', '......xs', '...x..xm', '...sx.xs',
            '..xsxxms', '..xmgxms', '..xsgxmx', '.xmssxms', '.xRmmxmg',
            'xsRsggxm', 'xRsmxxgg', 'xmx..xxx', 'xx......', '........'],
        # Lanzadores superpuestos y dos cuernos que flanquean el misil superior.
        'heavy-cylon': [
            '.......x', '......xs', '......xm', '.x...xgm', '.sx..xgm',
            '.msxxsss', '.xRsxRRR', '.xRmxggx', '.xRsxsss', '.xsmxggg',
            'xsmgmsss', 'xsxmxggg', 'xmxxmsss', 'xx..xxxx', '........'],
        # Nariz larga y hojas de cola barridas hacia atrás.
        'eviscerator': [
            '.......x', '.......s', '......xs', '......xs', '.....xms',
            '.....xgg', '....xsss', '...xmsmx', '..xsmxms', '..xmxsmg',
            '...xmsmg', '..xsRxgm', '.xsRx.xg', 'xsmx..xx', 'xx......'],
        # Triángulo de tres ojivas con la superior adelantada.
        'deluge': [
            '.......x', '......xr', '...x.xbb', '..xrxxbb', '.xbbxggg',
            '.xbbxxrr', 'xgggxxbb', 'xrrrxbmx', 'xbbbxmbb', 'xbmbxggg',
            'xbmbxbbb', 'xrrrxxrr', '.xgggmgg', '..xxxxxx', '.....xxx'],
        # Raíles separados y timones exteriores en flecha.
        'pegasus': [
            '...x....', '...r....', '..xsx...', '..xsm...', '..xggx..',
            '.xbbsx..', '.xbbbxgg', '.xrrbxrx', '.xbbbxrs', '.xmbbxrs',
            '.xbbbxgg', 'xbbbrrxx', 'xrbggx.x', 'rx.xx...', 'x.......'],
        # Dardos oscuros sobre dos bancos de tubos con contramarco plateado.
        'saturation': [
            '.......x', '......xs', '...x.xgm', '..xsxxgm', '.xmgxsss',
            '.xggxggg', 'xsssmxRR', 'xmggxssx', 'xgsmsmss', 'xRgggmmm',
            'xRsmsxgg', 'xsxxgsss', '.xmxxggg', '..xx.xxx', '...x....'],
        # Espina roja entre torpedos gemelos y arcos de coraza.
        'basestar': [
            '....x...', '...xsx..', '...xsx..', 'x.xmsx..', 'x.xggx.x',
            'msxmssxs', 'xsxmssxR', 'xRsmssxx', 'xRsmssxR', 'xRsmssxR',
            'xmxgggxs', 'xsxmssxm', '.sxgggxx', '.x.xRx.x', '...xxx..']
    }
    im = Image.new('RGBA',(15,15))
    draw = ImageDraw.Draw(im)
    for y, mitad in enumerate(trazos[modelo]):
        for x, tono in enumerate(mitad + mitad[-2::-1]):
            draw.point((x,y),paleta[tono])
    return im


def tercera(modelo, placa, rect):
    # La simetría se aplica al contorno. Los reflejos son deliberadamente asimétricos.
    ink, steel, pale = '#0b1018', '#5b6c86', '#fff4db'
    red, silver, hot = '#b42421', '#f2f7ff', '#ff281b'
    if modelo == 'hurricane':
        # A media escala los seis tubos se leen como dos reflejos y una abrazadera.
        rect(ink, 10,21,6,12)
        for x in (10.6,13.6):
            rect(silver, x,22,1.8,8)
        rect(steel, 10,21,6,1.3)
        rect(ink, 12,21,2,1.25)
        rect(red, 10,23,6,1.35)
        rect(pale, 10,27,6,1.5)
        placa(ink, 0,29, 6,29, 8,30, 8,33, 10,35, 10,39, 7,42, 0,42)
        placa(pale, 4,30, 7,30, 7,33, 9,35, 9,39, 7,41, 4,40)
        placa(red, 6,33, 8,34, 8,40, 6,41)
        rect(steel, 10,30,6,11)
        rect(pale, 11,30,4,9)
        rect(red, 11,32,4,2)
        for y in (36,38):
            rect(ink, 11,y,4,1)
    elif modelo == 'eagle':
        rect(ink, 10,21,6,4)
        rect(silver, 11,21.8,4,2.2)
        rect(ink, 12,21,2,1.25)
        rect(ink, 11,22.4,1.3,1.5)
        rect(ink, 11,29,4,4)
        rect(silver, 11.6,29,2.2,4)
        placa(ink, 0,32, 4,29, 12,37, 11,43, 4,42, 3,45, 0,45)
        placa(pale, 3,33, 4,31, 11,37, 10,42, 3,41)
        placa(red, 3,35, 11,38, 10,40, 3,37)
        rect(steel, 10,32,6,12)
        rect(pale, 11,32,4,9)
        for y in (37,39,41):
            rect(ink, 11,y,4,1.2)
    elif modelo == 'slicer':
        # Dos filos muy finos dejan a la vista el eje central.
        rect(ink, 11,29,4,5)
        rect(silver, 11.6,29,2.2,5)
        placa(ink, 0,32, 4,32, 6,25, 9,34, 8,39, 3,44, 0,45)
        placa(steel, 2,34, 5,32, 6,27, 8,34, 7,38, 1,43)
        placa(silver, 4,34, 6,27, 7,36, 2,41)
        placa(hot, 3,35, 5,35, 4,39, 2,41)
        placa(silver, 0,30, 2,35, 0,42)
    elif modelo == 'blitzer':
        rect(ink, 10,21,6,6)
        rect(steel, 10,22,6,4)
        rect(silver, 11.4,22,2.5,4)
        rect(hot, 10,26,6,1.3)
        placa(ink, 0,29, 5,28, 9,27, 12,33, 12,39, 6,43, 0,45)
        for y in (28,32,36):
            placa(steel, 4,y+1, 9,y, 11,y+3, 6,y+6, 4,y+5)
            placa(silver, 5,y+2, 9,y, 11,y+3, 9,y+2, 5,y+4)
        for x in (8,15):
            rect(hot, x,32,3,8)
            rect('#ff9a83', x+.4,33,1,5)
        placa(silver, 0,29, 1.45,34, 1,40, 0,43)
    elif modelo == 'mole':
        yellow = '#ffcb21'
        rect(yellow, 10,22,6,2)
        rect(ink, 10,25,6,1.3)
        placa(ink, 0,28, 5,28, 5,30, 9,30, 10,33, 9,41, 0,42)
        rect(yellow, 8,28,10,2)
        for x in (4.5,17):
            rect(yellow, x,31,4.5,8)
            for y in (32,36):
                rect(ink, x,y,4.5,1.5)
        for x in (9,15):
            rect(silver, x,30,2,10)
        for y in (31,34,37,40):
            rect('#ffae39', 11,y,4,1.6)
    else:
        raise ValueError(modelo)


def segunda(modelo, placa, rect):
    # Los offsets de estas placas están referidos directamente al lienzo de 26×58.
    ink, pale, iron, steel = '#10151c', '#eee4cd', '#3d4754', '#8996aa'
    silver, crimson, hot = '#eaf2ff', '#a82522', '#ff241b'
    if modelo == 'claw':
        placa(ink, 0,29, 4,29, 5,26, 8,30, 9,35, 7,40, 3,41, 0,42)
        placa(pale, 3,31, 5,27, 7,31, 8,35, 6,39, 3,38)
        placa(crimson, 3,33, 8,34, 8,36, 3,35)
        rect(iron, 11,29,4,11)
        rect(pale, 11,33,4,5)
        rect(crimson, 12,33,2,5)
        rect(steel, 10,39,6,1)
    elif modelo == 'tempest':
        placa(ink, 0,29, 5,29, 6,28, 10,28, 12,31, 12,42, 10,44, 0,44)
        placa(crimson, 5,29, 10,29, 11,32, 11,42, 5,42)
        placa(pale, 5,29, 10,29, 11,32, 11,36, 5,36)
        placa(pale, 5,39, 11,39, 10,42, 5,42)
        for x in (9,15):
            rect(silver, x,27,2,8)
            rect(iron, x,31,2,2)
        rect(steel, 11,30,4,4)
        rect(pale, 10,35,6,7)
        for y in (37,40):
            rect(iron, 11,y,4,1.5)
    elif modelo == 'biter':
        placa(ink, 0,29, 4,29, 5,25, 8,29, 9,35, 7,39, 2,43, 0,43)
        placa(steel, 5,26, 8,30, 8,36, 4,40, 5,35, 4,31)
        placa(silver, 5,26, 8,31, 8,35, 6,33)
        placa(iron, 0,29, 3,30, 4,36, 0,42)
        placa(hot, 0,31, 2,35, 1,39, 0,40)
        placa(silver, 2,36, 5,35, 2,39)
    elif modelo == 'crippler':
        placa(ink, 0,30, 4,30, 9,34, 11,39, 10,45, 5,42, 2,46, 0,47)
        placa(steel, 3,30, 9,35, 10,39, 10,44, 6,40)
        placa(silver, 3,30, 8,34, 10,39, 7,37)
        placa(hot, 3,35, 6,39, 6,42, 4,40)
        placa(iron, 0,28, 2,30, 3,39, 0,46)
        placa(silver, 0,28, 2,34, 1,40, 0,44)
        for y in (34,37):
            rect(iron, 11,y,4,1)
    elif modelo == 'augur':
        # La corona amarilla solo enmarca una boca, común a ambos lados de la cuna.
        for x in (10,15):
            rect('#ffc21f', x,22,1.25,2.5)
        placa(ink, 0,29, 5,29, 7,27, 11,32, 12,37, 9,43, 3,45, 0,44)
        placa('#ca790c', 7,28, 10,32, 11,37, 8,42, 5,43, 7,37)
        placa('#ffcd24', 7,28, 10,32, 11,37, 8,39, 7,36)
        placa(ink, 7,32, 11,34, 11,36, 7,34)
        for x in (7,17):
            rect(silver, x,28,2,13)
            rect('#ffc02a', x,33,2,2)
        rect(iron, 10,29,6,14)
        for y in (30,34,38):
            rect('#d39d59', 11,y,4,2)
        rect(silver, 11,30,4,2)
    else:
        raise ValueError(modelo)


def vuelo(modelo):
    s = 8
    canvas = Image.new('RGBA', (26*s, 58*s))
    d = ImageDraw.Draw(canvas)
    dy = 0
    sombra, acero, luz = '#14181f', '#59606b', '#e8edf2'

    def placa(color, *pts):
        for sign in [-1, 1]:
            d.polygon([(round((13+x*sign)*s-.5), round((y+dy)*s-.5)) for x, y in zip(pts[::2], pts[1::2])], color)

    def rect(color, x, y, w, h):
        d.rectangle((int(x*s), int((y+dy)*s), int((x+w)*s)-1, int((y+dy+h)*s)-1), color)

    # Un alma clara flanqueada por dos sombras sobrevive al muestreo a media escala.
    falcon = modelo in ('A', 'B', 'falcon')
    r = 2 if falcon or modelo in ('claw', 'biter', 'crippler', 'slicer', 'eagle') else 2.5
    rect(sombra, 13-r, 21, r*2, 12 if falcon else 8)
    rect(acero, 13-r+.6, 21, 2*r-1.2, 10 if falcon else 8)
    rect(luz, 12, 22, 1.8, 8 if falcon else 7)
    rect(sombra, 13-r-.5, 21, 2*r+1, 1.95)
    rect('#cdd3da', 13-r, 21.3, 2*r, 1.25)
    rect('#080b10', 12, 21, 2, 1.05)

    if modelo not in ('A', 'B'):
        # En la Glaive el gris medio del tubo se fundía con los paneles.
        rect('#090d16', 13-r, 22.8, 2*r, 6.2)
        rect('#f8fbff', 11.625, 22.8, 2.25, 6.2)
    # Los hombros de los chasis pesados arrancan en el eje de giro.
    dy = 0 if falcon else 2
    if modelo in CUARTA.values():
        dy = 0
        cuarta(modelo, placa, rect)
    elif modelo in TERCERA.values():
        dy = 0
        tercera(modelo, placa, rect)
    elif modelo in SEGUNDA.values():
        dy = 0
        segunda(modelo, placa, rect)
    elif falcon:
        y = {'A': 28, 'B': 26, 'falcon': 29}[modelo]
        placa(sombra, 0,y, 5,y, 8,y+2, 8,y+10, 5,y+13, 0,y+13)
        placa('#897c73', 0,y+1, 5,y+1, 7,y+3, 7,y+9, 4,y+12, 0,y+12)
        placa('#e8dfc8', 3,y+.5, 6,y+1, 7,y+3, 7,y+8, 4,y+9, 3,y+6)
        placa('#af2420', 3.5,y+4, 7,y+3, 7,y+5, 3.5,y+6)
        w = 2 if modelo == 'B' else 3
        rect(sombra, 13-w, y-1, 2*w, 10)
        rect(acero, 14-w, y, 2*w-2, 3)
        rect('#efe1cb', 11, y+4, 4, 6)
        rect('#94887f', 11, y+9, 4, 1.5)
    elif modelo == 'jugulator':
        placa(sombra, 0,27, 4,27, 8,29, 11,34, 10,39, 7,43, 3,45, 0,42)
        placa('#8995a7', 3,27.5, 7,29, 10,34, 9,39, 5,43, 6,39, 6,35)
        placa(luz, 3,27.5, 7,29.5, 9,33, 9,36, 7,33, 5,32)
        placa('#364351', 0,28, 2,28, 5,35, 4,41, 0,43)
        placa('#c4cddd', 0,28, 1,28, 3,34, 0,37)
        placa('#ff3024', 0,38, 4,36.5, 3,39, 0,40)
    elif modelo == 'honey':
        placa(sombra, 0,27, 8,27, 11,30, 11,41, 9,44, 0,44)
        placa('#c27b0e', 6,28, 8,28, 10,30, 10,41, 6,42)
        placa('#ffca32', 6,28, 8,28, 10,30, 10,37, 6,35)
        placa(sombra, 6,30, 10,32, 10,34, 6,32)
        for x in (8, 16):
            rect(acero, x, 28, 2, 13)
            rect(luz, x, 29, 1.3, 9)
        rect('#85673a', 11, 29, 4, 13)
        rect('#ffc243', 11, 30, 4, 4)
        for y in (35, 38, 41):
            rect(sombra, 11, y, 4, 1.5)
    else:
        raise ValueError(modelo)
    native = canvas.resize((26, 58), Image.Resampling.LANCZOS)
    # Suprimir el rebote del filtro en los márgenes sin desplazar el pivote.
    halo = native.getchannel('A').point(lambda a: 255 if a <= 4 else 0)
    native.paste((0, 0, 0, 0), (0, 0, *native.size), halo)
    return native


def exportar(repo, job, size):
    """El mismo maestro en ambos tamaños de tienda. Sin recomponer la vista de vuelo."""
    modelo = CHASIS[job['chassis']]
    if job['method'] == 'mount':
        if __package__:
            from .vuelo3d import MODELOS, planta
        else:
            from vuelo3d import MODELOS, planta
        if job['chassis'] in MODELOS:
            return planta(job['chassis'], size, job['offset'])
        if job['id'] == TORRE:
            return undertow(size, job['offset'])
        if job['chassis'] in SEPTIMA:
            return vuelo_final(job['chassis'], size, job['offset'])
        if job['kind'] == 'missile':
            if size != (15, 15) or tuple(job['offset']) != (0, 0):
                raise ValueError('Revisar pozo de lanzamiento de ' + modelo)
            return lanzador(modelo)
        if size != (26, 58) or tuple(job['offset']) != (0, 8):
            raise ValueError('Revisar pivote y boca para ' + modelo)
        return vuelo(modelo)
    stem = modelo + ('-p' if job['premium'] else '')
    masters = repo/'docs/arsenal_propio/torretas'
    if job['id'] == CARABINA:
        masters /= 'octava'
    elif job['chassis'] in SEGUNDA:
        masters /= 'segunda'
    elif job['chassis'] in TERCERA:
        masters /= 'tercera'
    elif job['chassis'] in CUARTA:
        masters /= 'cuarta'
    elif job['chassis'] in QUINTA:
        masters /= 'quinta'
    elif job['chassis'] in SEXTA:
        masters /= 'sexta'
    elif job['chassis'] in SEPTIMA:
        masters /= 'septima/maestros'
        stem = FICHAS[job['id']]
    if job['warhead'] and job['chassis'] not in SEPTIMA:
        stem += '-' + job['warhead']
    with Image.open(masters/f'{stem}.png') as source:
        store = source.convert('RGBA').resize((360, 360), Image.Resampling.LANCZOS)
    return store if size == store.size else store.resize(size, Image.Resampling.LANCZOS)
