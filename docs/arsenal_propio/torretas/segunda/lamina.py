"""Compara miniaturas sin retoques y siluetas de vuelo sobre fondo uniforme."""
from pathlib import Path
import argparse
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
from cenital import SEGUNDA, TERCERA

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('base', type=Path)
parser.add_argument('--tercera', action='store_true')
args = parser.parse_args()
base = args.base
models = TERCERA if args.tercera else SEGUNDA
if args.tercera:
    here = here.parent / 'tercera'
industry = 'Industrial colonial' if args.tercera else 'Industrial Cylon'
repo = here.parents[3]
sheet = Image.new('RGB', (1184, 742), '#101923')
draw = ImageDraw.Draw(sheet)
light, gray = '#f1f3f7', '#a5b7c7'


def label(x, y, text, size=15, color=light, bold=False, anchor='lm'):
    font = 'DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'
    draw.text((x,y), text, color, font=ImageFont.truetype(font,size), anchor=anchor)


def put(art, x, y):
    sheet.paste(art, (x-art.width//2,y-art.height//2), art)


label(32,41,'Torretas de Cyrannus',29,bold=True)
label(1150,41,f'SERIE  0{3 if args.tercera else 2}     /     ENDLESS SKY  0.11.4',14,gray,True,'rm')
draw.line((32,77,1150,77),'#465465')
draw.rectangle((0,337,1183,536),'#1b2835')
for y,title,info in [(236,'Antes','180 × 180'),(434,'Ahora','180 × 180'),(629,'Vuelo','1×  y  5×')]:
    label(32,y-10,title,17,bold=True)
    label(32,y+14,info,14,gray)
for i, (model, slug) in enumerate(models.items()):
    x = 248 + i*203
    file = model.lower().replace(' ','_')+'.png'
    family, hue = [('Colonial','#ff9981'),('Colonial','#ff9981'),('Cylon','#8dd7f1'),
                   ('Cylon','#8dd7f1'),(industry,'#fec461')][i]
    label(x,110,slug.title(),21,light,True,'mm')
    label(x,134,family,14,hue,False,'mm')
    for root,y in ((base,239),(repo,437)):
        art = Image.open(root/'images/outfit/cyrannus_arsenal'/file).convert('RGBA')
        put(art,x,y)
    art = Image.open(repo/'images/hardpoint/cyrannus'/file).convert('RGBA')
    put(art,x-60,596)
    put(art.resize((130,290),Image.Resampling.NEAREST),x+14,593)
draw.line((32,701,1150,701),'#465465')
label(32,721,'Imágenes de textura sobre fondo uniforme. Las capturas del motor están en el informe de pruebas.',13,gray)
sheet.save(here/'muestra.png',optimize=True)

# Prueba de reconocimiento por silueta sin el color de la facción ni los nombres.
sheet = Image.new('RGB',(1014,212),'#172231')
for i,model in enumerate(models):
    file = model.lower().replace(' ','_')+'.png'
    art = Image.open(repo/'images/outfit/cyrannus_arsenal'/file).convert('RGBA')
    gray = ImageOps.grayscale(art).convert('RGBA')
    gray.putalpha(art.getchannel('A'))
    put(gray,107+200*i,106)
sheet.save(here/'gris.png',optimize=True)
