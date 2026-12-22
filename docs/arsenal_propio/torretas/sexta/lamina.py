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
blind = Image.new('RGB',(820,204),'#172433')


def label(x, y, text, n, color=white, font='Sans-Bold', anchor='mm'):
    face = ImageFont.truetype('DejaVu'+font+'.ttf', n)
    pen.text((x,y),text,fill=color,font=face,anchor=anchor)


def put(target, pic, x, y):
    target.paste(pic,(x-pic.width//2,y-pic.height//2),pic)


def art(root, key, suffix=''):
    return Image.open(root/'images'/(key+suffix+'.png')).convert('RGBA')


label(32,48,'Lanzamisiles XL de Cyrannus',38,anchor='lm')
label(1478,48,'SERIE 06    /    ENDLESS SKY  0.11.4',19,blue,'SansMono','rm')
pen.line((32,91,1480,91),'#465f77',2)
for top,bottom,fill in [(192,495,'#1c2e41'),(498,680,'#142335'),(790,900,'#142335')]:
    pen.rectangle((24,top,1487,bottom),fill)
for y,title,caption,color in [(343,'Shield','Actual',blue),(589,'Hull','Actual',gold),
                              (737,'Vuelo','1×  y  5×',white),(845,'Antes','Shield',muted)]:
    label(43,y-12,title,24,color,anchor='lm')
    label(43,y+19,caption,17,muted,'Sans','lm')
for i,shield in enumerate(catalog[:4]):
    hull = catalog[i+4]
    chassis = jobs[store[shield]]['chassis']
    assert jobs[store[hull]]['chassis'] == chassis
    x = 331+330*i
    family, title = chassis.removesuffix(' Battery').split(' ',1)
    color = '#ffae91' if family=='Colonial' else '#91e2fc'
    label(x,125,family.upper()+f"   /   {(3,2,4,2)[i]} MISILES",16,color,'SansMono-Bold')
    label(x,161,title.removeprefix('HD-X40(M) '),26)
    hero = art(repo,store[shield],'@2x').resize((320,320),Image.Resampling.LANCZOS)
    put(sheet,hero,x,329)
    put(sheet,art(repo,store[hull]),x,589)
    pic = art(repo,mount[chassis])
    put(sheet,pic,x-57,739)
    put(sheet,pic.resize((75,75),Image.Resampling.NEAREST),x+20,739)
    put(sheet,art(before,store[shield]).resize((108,108),Image.Resampling.LANCZOS),x,845)
    raw = art(repo,store[shield])
    mono = ImageOps.grayscale(raw).convert('RGBA')
    mono.putalpha(raw.getchannel('A'))
    put(blind,mono,110+i*200,102)
sheet.save(here/'muestra.png',optimize=True)
blind.save(here/'gris.png',optimize=True)

# Comprobar la cobertura contra las rutas de montaje, sin incluir tubos fijos.
rows = [
    ('M', ('HD-M50 Thunderbolt','Mangonel','Medium Support','Punisher')),
    ('H', ('Heavy Missile','Trebuchet','Heavy Missile','Eviscerator')),
    ('XL', ('HD-X40(M) Deluge','Pegasus','Saturation XL','Basestar')),
]
sheet = Image.new('RGB',(1400,1156),'#0c1623')
pen = ImageDraw.Draw(sheet)
label(40,49,'Lanzamisiles de Cyrannus',38,anchor='lm')
label(1360,49,'12 BATERÍAS   /   SHIELD',18,blue,'SansMono-Bold','rm')
for i,(family,color) in enumerate([('COLONIALES','#ffad89'), ('CYLON','#96e3ff')]):
    x = 131+i*627
    pen.line((x,94,x+603,94),color,3)
    label(x+301,126,family,19,color,'SansMono-Bold')
included = set()
for i,(size,titles) in enumerate(rows):
    y = 158+i*329
    label(67,y+147,size,32,white,'SansMono-Bold')
    for j,title in enumerate(titles):
        family = 'Colonial' if j<2 else 'Cylon'
        key = f'{family} {title} Battery'
        included.add(key)
        x = 277+j*309+(10 if j>=2 else 0)
        pen.rectangle((x-147,y,x+147,y+311),'#182839')
        pic = art(repo,store[key+' (Shield)'],'@2x').resize((280,280),Image.Resampling.LANCZOS)
        put(sheet,pic,x,y+128)
        label(x,y+279,title,21)
assert included == {job['chassis'] for job in jobs.values() if job['method']=='mount' and job['kind']=='missile'}
sheet.save(here/'arsenal.png',optimize=True)
