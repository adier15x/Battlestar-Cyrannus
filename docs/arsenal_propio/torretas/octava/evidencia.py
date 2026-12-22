"""Comprueba dos perfiles de juego y monta las capturas sin retocar sus píxeles."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont, ImageChops

HERE = Path(__file__).resolve().parent
IMAGES = HERE.parents[3]/'images'
OLD, NEW = map(Path, sys.argv[1:3])
OUT = HERE/'pruebas'
OUT.mkdir(exist_ok=True)
BLUE, PANEL, LIGHT, GOLD = '#0a111d', '#101e2f', '#e2efff', '#ffb358'


def label(im, x, y, text, size=17, ink=LIGHT, weight='Sans'):
    font = ImageFont.truetype('DejaVu'+weight+'.ttf', size)
    ImageDraw.Draw(im).text((x,y), text, fill=ink, font=font, anchor='lm')


def frame(root, key):
    with Image.open(root/'raw'/(key+'.ppm')) as im:
        return im.convert('RGB')


def trace(root):
    lines = (root/'log').read_text().splitlines()
    if any(s.startswith(('FALLO,','Casos fallidos')) for s in lines):
        raise ValueError('Ensayo fallido')
    return [s for s in lines if s.startswith(('CASO,','FICHA,','PUERTO,','FABRICA,'))]


def stock(lines):
    for count, name in ((2,'Husk'),(4,'Maw'),(6,'Eclipse')):
        ports = [(round(400+float(x)), round(400+float(y))) for _,_,x,y in
                 (s.split(',') for s in lines if s.startswith('PUERTO,Undertow '+name+','))]
        assert len(ports)==count
        before, after = (frame(r, f'flota{count}') for r in (OLD,NEW))
        diff = ImageChops.difference(before,after)
        for x,y in ports:
            bounds = (x-10,y-10,x+10,y+10)
            assert diff.crop(bounds).getbbox(), name
            diff.paste('black',bounds)
        assert not diff.getbbox(), name
        for im, version in ((before,'antes'),(after,'ahora')):
            im.save(OUT/f'{name}-{version}.png')
    for root, version in ((OLD,'antes'),(NEW,'ahora')):
        frame(root,'tienda1').save(OUT/f'tienda-{version}.png')


def panel(cases):
    name = cases[0][2]
    out = Image.new('RGB',(1090,1080),BLUE)
    label(out,22,34, name,23,GOLD,'Sans-Bold')
    for j, title in enumerate(('Antes  1×','Ahora  1×','Reposo  4×','Giro  4×','Disparo  4×','Salida  4×')):
        label(out,93+164*j,81,title)
    assert {row[4] for row in cases} == {'0','90','180','270','45'} and len(cases)==5
    for i, row in enumerate(cases):
        key = row[1]
        assert float(row[11]) < .001 and float(row[7]) >= 8
        y = 105+i*194
        label(out,12,y+93,row[4]+'°',18,GOLD)
        old = frame(OLD,key+'-reposo')
        new = frame(NEW,key+'-reposo')
        delta = ImageChops.difference(old,new).getbbox()
        if key.startswith('control-'):
            assert delta is None
        else:
            assert delta and min(delta[:2]) >= 86 and max(delta[2:]) <= 106
        for j, im in enumerate((old,new)):
            out.paste(im.crop((16,4,176,188)),(88+j*164,y))
        for j, stage in enumerate(('reposo','giro','uso','salida')):
            im = frame(NEW,key+'-'+stage).crop((76,73,116,119))
            out.paste(im.resize((160,184),Image.Resampling.NEAREST),(416+j*164,y))
    out.save(OUT/(cases[0][1].rsplit('-',1)[0]+'.png'))


def cover():
    im = Image.new('RGB',(1060,710),BLUE)
    label(im,34,34,'CYRANNUS   /   SERIE 08',18,GOLD,'SansMono-Bold')
    d = ImageDraw.Draw(im)
    for x,w in ((30,436),(476,554)):
        d.rectangle((x,69,x+w,449), PANEL)
    label(im,53,104,'Archive Breach Carbine',25,LIGHT,'Sans-Bold')
    label(im,500,104,'Torre de extracción Undertow',25,LIGHT,'Sans-Bold')
    def asset(path, x, y, size):
        sprite = Image.open(IMAGES/path).convert('RGBA')
        sprite = sprite.resize(size,Image.Resampling.NEAREST if size[0]>sprite.width else Image.Resampling.LANCZOS)
        im.paste(sprite, (x-size[0]//2,y-size[1]//2),sprite)
    asset('outfit/cyrannus_arsenal/archive_breach_carbine@2x.png',244,264,(338,338))
    asset('outfit/cyrannus_arsenal/undertow_extraction_turret@2x.png',640,270,(296,296))
    asset('hardpoint/cyrannus/undertow_extraction_turret.png',905,269,(156,180))
    label(im,602,417,'Tienda',17)
    label(im,857,417,'Vuelo  6×',17)
    label(im,34,485,'UNDERTOW ECLIPSE    /    CAPTURAS EN VUELO',17,GOLD,'SansMono-Bold')
    for j, (root, phase, title) in enumerate(((OLD,'reposo','Antes'),(NEW,'reposo','Ahora'),
                                             (NEW,'giro','Giro'),(NEW,'uso','Disparo'),(NEW,'salida','Salida'))):
        image = frame(root,'undertow-4-0-'+phase).crop((71,80,121,112))
        im.paste(image.resize((200,128),Image.Resampling.NEAREST),(30+j*200,511))
        label(im,38+j*200,668,title+'  4×')
    im.save(HERE/'muestra.png')


if __name__ == '__main__':
    data = trace(NEW)
    assert data == trace(OLD), 'Las trazas de las dos versiones difieren'
    rows = [line.split(',') for line in data if line.startswith('CASO,')]
    assert len(rows)==35
    stock(data)
    for group,n in [('undertow',5),('control',2)]:
        for i in range(n):
            panel([row for row in rows if row[1].startswith(f'{group}-{i}-')])
    (OUT/'trazas.txt').write_text('\n'.join(data)+'\n')
    cover()
