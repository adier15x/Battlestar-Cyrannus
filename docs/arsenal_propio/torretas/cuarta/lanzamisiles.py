"""Comparación de las dos revisiones de la serie 04, con sus texturas de tienda."""
from io import BytesIO
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageFont

here = Path(__file__).resolve().parent
repo = here.parents[3]
original = '3d5c3c0a012c32b1feae719663c262ff0abcf12b'
sheet = Image.new('RGB', (1296, 856), '#0c1521')
pen = ImageDraw.Draw(sheet)
white, muted, blue, gold = '#f2f6fb', '#adbed1', '#69dcff', '#ffbb59'


def label(x, y, text, size, color=white, font='Sans-Bold', anchor='mm'):
    face = ImageFont.truetype(f'DejaVu{font}.ttf', size)
    pen.text((x, y), text, font=face, anchor=anchor, fill=color)


def draw_model(name, version, x, y, size, previous=False):
    src = here / (name.lower() + '-' + version + '.png')
    if previous:
        ref = f'{original}:{src.relative_to(repo).as_posix()}'
        src = BytesIO(subprocess.check_output(['git', '-C', str(repo), 'show', ref]))
    with Image.open(src) as im:
        art = im.convert('RGBA').resize((size, size), Image.Resampling.LANCZOS)
        sheet.paste(art, (x-size//2, y-size//2), art)


label(35, 48, 'Lanzamisiles de Cyrannus', 38, anchor='lm')
label(1260, 48, 'ARSENAL   /   SERIE 04     +     REV. 02', 18, blue, 'SansMono', 'rm')
pen.line((36, 93, 1260, 93), '#486178')
models = [('Thunderbolt', 'Misiles gemelos sobre raíles'),
          ('Mangonel', 'Dos bloques de seis celdas'),
          ('Punisher', 'Torpedo entre mandíbulas Cylon')]
for i, (name, caption) in enumerate(models):
    x = 232 + 416*i
    pen.rectangle((x-201, 114, x+201, 589), '#172739')
    pen.rectangle((x-201, 604, x+201, 824), '#121f2e')
    label(x, 152, name, 30)
    label(x, 187, caption, 19, muted, 'Sans')
    draw_model(name, 'shield', x, 381, 380)
    label(x, 556, 'SHIELD', 19, blue, 'SansMono-Bold')
    pen.line((x, 627, x, 800), '#36465c')
    draw_model(name, 'hull', x-100, 697, 180)
    draw_model(name, 'shield', x+100, 697, 180, True)
    label(x-100, 795, 'HULL', 18, gold, 'SansMono-Bold')
    label(x+100, 795, 'SHIELD ANTERIOR', 17, muted, 'SansMono')
sheet.save(here/'lanzamisiles.png', optimize=True)
