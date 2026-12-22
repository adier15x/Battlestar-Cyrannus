"""Láminas de texturas originales y actuales. Las capturas se generan por separado."""
from pathlib import Path
import json
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

here = Path(__file__).resolve().parent
repo = here.parents[3]
before = Path(sys.argv[1])
jobs = json.loads((here.parents[1]/'recursos.json').read_text())
thumb = {j['id']: k for k,j in jobs.items() if j['method']=='store'}
mount = {j['chassis']: k for k,j in jobs.items() if j['method']=='mount'}
catalog = [r.split('\t')[1] for r in (here/'catalogo.tsv').read_text().splitlines()]
light, gray = '#f4f6f9', '#abc1d2'
sheet = Image.new('RGB',(1180,1254),'#101a25')
draw = ImageDraw.Draw(sheet)
blind = Image.new('RGB',(1020,408),'#172433')


def label(x, y, text, n, color=light, bold=False, anchor='lm'):
    font = ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf', n)
    draw.text((x,y),text,font=font,fill=color,anchor=anchor)


def put(target, art, x, y):
    target.paste(art,(x-art.width//2,y-art.height//2),art)


label(29,38,'Torretas de Cyrannus',30,bold=True)
label(1150,38,'SERIE  04     /     ENDLESS SKY  0.11.4',14,gray,True,'rm')
for row in range(2):
    y=71+row*568
    draw.line((29,y,1151,y),'#48596b')
    draw.rectangle((0,y+240,1180,y+420),'#202f40')
    for dy,title,info in [(149,'Antes','180 × 180'),(330,'Ahora','180 × 180'),(480,'Vuelo','1×  y  4×')]:
        label(31,y+dy-8,title,19,bold=True)
        label(31,y+dy+19,info,14,gray)
    for i in range(5):
        j=row*5+i
        x=246+203*i
        name=catalog[j]
        chassis=jobs[thumb[name]]['chassis']
        family=['Colonial']*3+['Cylon']*3+['Industrial Cylon','Misiles coloniales','Misiles coloniales','Misiles Cylon']
        hue=['#ffa78e']*3+['#91e2fc']*3+['#ffcb53','#ffa78e','#ffa78e','#91e2fc']
        title=chassis.split()[-2] if j>=7 else name.split()[0]
        label(x,y+29,title,21,light,True,'mm')
        label(x,y+53,family[j],14,hue[j],False,'mm')
        for root,dy in ((before,149),(repo,330)):
            pic=Image.open(root/'images'/(thumb[name]+'.png')).convert('RGBA')
            put(sheet,pic,x,y+dy)
        mono=ImageOps.grayscale(pic).convert('RGBA')
        mono.putalpha(pic.getchannel('A'))
        put(blind,mono,110+i*200,104+row*200)
        spr=Image.open(repo/'images'/(mount[chassis]+'.png')).convert('RGBA')
        put(sheet,spr,x-50,y+471)
        # Ampliar solo el recorte visible. El PNG de juego conserva todos sus márgenes.
        crop=spr.crop(spr.getchannel('A').point(lambda a: 255 if a>=16 else 0).getbbox())
        put(sheet,crop.resize((crop.width*4,crop.height*4),Image.Resampling.NEAREST),x+16,y+485)
draw.line((29,1207,1151,1207),'#48596b')
label(30,1230,'Texturas de tienda y vuelo. Los lanzamisiles muestran la versión Shield. Las capturas del motor se incluyen en el informe.',14,gray)
sheet.save(here/'muestra.png',optimize=True)
blind.save(here/'gris.png',optimize=True)
