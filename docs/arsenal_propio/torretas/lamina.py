"""Hojas de render sin rótulos sobre la imagen. Ejecutar con la raíz original como argumento."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
from cenital import PILOTOS, vuelo

here = Path(__file__).resolve().parent
base = Path(sys.argv[1])


def put(sheet, art, cx, cy):
    sheet.paste(art, (cx-art.width//2, cy-art.height//2), art)


def label(im, x, y, text):
    ImageDraw.Draw(im).text((x,y), text, font=ImageFont.truetype('DejaVuSans.ttf', 15), fill='#a3c5d8')


if all((here/(m+'.png')).exists() for m in 'AB'):
    sheet = Image.new('RGB',(462,272),'#171b20')
    for i,m in enumerate('AB'):
        art = Image.open(here/f'{m}.png').convert('RGBA').resize((180,180),Image.Resampling.LANCZOS)
        put(sheet,art,230*i+109,90)
        label(sheet,230*i+10,12,m)
        for j,size in enumerate([1,.5,4]):
            art = vuelo(m).resize((int(26*size),int(58*size)),
                Image.Resampling.NEAREST if size==4 else Image.Resampling.LANCZOS)
            put(sheet,art,230*i+[28,73,141][j],222)
    sheet.save(here/'bocetos.png')

sheet = Image.new('RGB',(840,612),'#111c28')
for i,title in enumerate(('Antes','Prototipo','Sin color')):
    y = 22+i*200
    label(sheet,14,y+67,title)
    label(sheet,14,y+91,'180 × 180')
    for j,model in enumerate(PILOTOS):
        root = base if not i else here.parents[2]
        file = model.lower().replace(' ','_')+'.png'
        im = Image.open(root/'images/outfit/cyrannus_arsenal'/file).convert('RGBA')
        if i==2:
            gray = ImageOps.grayscale(im).convert('RGBA')
            gray.putalpha(im.getchannel('A'))
            im = gray
        put(sheet,im,238+235*j,y+85)
sheet.save(here/'muestra.png',optimize=True)
