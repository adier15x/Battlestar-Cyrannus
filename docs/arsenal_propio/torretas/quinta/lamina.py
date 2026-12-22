"""Compone las texturas de ambas versiones sin recurrir al motor."""
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

here = Path(__file__).resolve().parent
repo = here.parents[3]
before = Path(sys.argv[1])
jobs = json.loads((here.parents[1]/'recursos.json').read_text())
store = {job['id']: key for key,job in jobs.items() if job['method']=='store'}
mount = {job['chassis']: key for key,job in jobs.items() if job['method']=='mount'}
catalog = [row.split('\t')[1] for row in (here/'catalogo.tsv').read_text().splitlines()]
white, muted, blue, gold = '#f3f6fa', '#a3b9ce', '#6ddaff', '#ffba58'
sheet = Image.new('RGB',(1512,914),'#0c1623')
pen = ImageDraw.Draw(sheet)
blind = Image.new('RGB',(1020,204),'#172433')


def label(x, y, text, n, color=white, font='Sans-Bold', anchor='mm'):
    face = ImageFont.truetype('DejaVu'+font+'.ttf', n)
    pen.text((x,y),text,fill=color,font=face,anchor=anchor)


def put(target, pic, x, y):
    target.paste(pic,(x-pic.width//2,y-pic.height//2),pic)


def art(root, key, suffix=''):
    return Image.open(root/'images'/(key+suffix+'.png')).convert('RGBA')


label(32,48,'Lanzamisiles de Cyrannus',38,anchor='lm')
label(1478,48,'SERIE 05    /    ENDLESS SKY  0.11.4',19,blue,'SansMono','rm')
pen.line((32,91,1480,91),'#465f77',2)
for top,bottom,fill in [(192,465,'#1c2e41'),(468,654,'#142335'),(773,892,'#142335')]:
    pen.rectangle((24,top,1487,bottom),fill)
for y,title,caption,color in [(330,'Shield','Actual',blue),(560,'Hull','Actual',gold),
                              (714,'Vuelo','1×  y  5×',white),(831,'Antes','Shield',muted)]:
    label(43,y-12,title,24,color,anchor='lm')
    label(43,y+19,caption,17,muted,'Sans','lm')
for i,shield in enumerate(catalog[:5]):
    hull = catalog[i+5]
    chassis = jobs[store[shield]]['chassis']
    assert jobs[store[hull]]['chassis'] == chassis
    x = 303+263*i
    family, title = chassis.removesuffix(' Battery').split(' ',1)
    color = '#ffae91' if family=='Colonial' else '#91e2fc'
    label(x,125,family.upper(),16,color,'SansMono-Bold')
    label(x,161,title,23)
    hero = art(repo,store[shield],'@2x').resize((262,262),Image.Resampling.LANCZOS)
    put(sheet,hero,x,327)
    put(sheet,art(repo,store[hull]),x,561)
    pic = art(repo,mount[chassis])
    put(sheet,pic,x-57,714)
    put(sheet,pic.resize((75,75),Image.Resampling.NEAREST),x+20,714)
    put(sheet,art(before,store[shield]).resize((118,118),Image.Resampling.LANCZOS),x,832)
    raw = art(repo,store[shield])
    mono = ImageOps.grayscale(raw).convert('RGBA')
    mono.putalpha(raw.getchannel('A'))
    put(blind,mono,110+i*200,102)
sheet.save(here/'muestra.png',optimize=True)
blind.save(here/'gris.png',optimize=True)
