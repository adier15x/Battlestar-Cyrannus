"""La torre dispara desde el centro. Las dos guías delanteras dejan libre el haz."""
from PIL import Image

CARABINA = 'Archive Breach Carbine'
TORRE = 'Undertow Extraction Turret'
OCTAVA = {(CARABINA, 'store'), (TORRE, 'mount')}
COLOR = dict(k='0b1320', a='31475a', s='758da0', p='b3ccdc', w='f6f8f2',
             b='083849', t='08788c', c='30bbca', r='be4b1e', n='ff8832', l='ffe5a8')
# Semiperfil izquierdo en píxeles 1×. El centro está entre las columnas 12 y 13.
PERFIL = (
    '.............',
    '.............',
    '......kk.....',
    '.....kwsk....',
    '.....kwak....',
    '.....kpak....',
    '....kwptk....',
    '....kwptk....',
    '....kwstk....',
    '...kwwstk....',
    '...kwptbk..kk',
    '..kwwptkkkspa',
    '..kwptkaspwwp',
    '..kwwckspknnn',
    '.kspctksknnlk',
    '.kapttkaknrkk',
    '.kbctbksknnrr',
    '.kbtbbkspknnn',
    '..kbakawppaaa',
    '..kskkawkkpss',
    '..kpwkawkknnn',
    '..kskkawkkpss',
    '...kbkapkkrrr',
    '...kctbsppaaa',
    '....kcttbbksk',
    '.....ktbakkak',
    '......kkasskk',
    '........kkkka',
    '.............',
    '.............',
)
SIZE = 2*len(PERFIL[0]), len(PERFIL)


def undertow(size, offset):
    if size != SIZE or tuple(offset) != (0, 0):
        raise ValueError('Revisar el origen del haz de Undertow')
    sprite = Image.new('RGBA', size)
    for y, row in enumerate(PERFIL):
        if len(row)*2 != size[0]:
            raise ValueError(row)
        for x, value in enumerate(row+row[::-1]):
            if value != '.':
                sprite.putpixel((x,y), (*bytes.fromhex(COLOR[value]), 255))
    return sprite
