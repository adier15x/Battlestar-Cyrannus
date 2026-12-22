"""Comparar las trazas de dos perfiles aislados y archivar fotogramas del motor."""
import csv
from collections import defaultdict
import gzip
from pathlib import Path
import sys
from PIL import Image, ImageChops, ImageDraw, ImageFont
from piezas import CATALOGO

OUT = Path(__file__).resolve().parent/'pruebas'
PHASES = ('reposo', 'giro', 'uso', 'salida')
FONT = ImageFont.truetype('DejaVuSans.ttf', 15)
HEADING = ImageFont.truetype('DejaVuSans-Bold.ttf', 18)


def log(root):
    lines = (root/'log').read_text().splitlines()
    if any(line.startswith(('FALLO,','Casos fallidos')) for line in lines):
        raise ValueError(f'Ensayo fallido en {root}')
    return [line.split(',') for line in lines if line.startswith(('FICHA,','CASO,'))]


def frame(root, name):
    path = root/'raw'/(name+'.ppm')
    with (path.open('rb') if path.exists() else gzip.open(str(path)+'.gz')) as stream:
        return Image.open(stream).convert('RGB')


def panel(roots, rows, key, name, hull):
    # Pares verticales, anterior arriba. El punto de montaje está en el centro de cada recorte.
    img = Image.new('RGB',(1120,88+len(rows)*280),'#0a111d')
    draw = ImageDraw.Draw(img)
    draw.text((16,11), f'{name}    /    {hull}', font=HEADING)
    for i, text in enumerate(('Reposo  1×','Reposo  4×','Giro  4×','Activación  4×','Salida o recogida  4×')):
        draw.text((225+195*i,56), text, '#a6c5de', FONT, anchor='mm')
    for r, (_, case, _, _, angle, *_) in enumerate(rows):
        top = 78+r*280
        draw.line((14,top-4,1097,top-4), '#2a4053')
        old = frame(roots[0], case+'-reposo')
        new = frame(roots[1], case+'-reposo')
        bounds = ImageChops.difference(old, new).getbbox()
        if key.startswith(('control-', 'undertow_extraction_turret-')):
            assert not bounds, case
        else:
            assert bounds and min(bounds[:2]) >= 84 and max(bounds[2:]) <= 108, (case, bounds)
        for n, root in enumerate(roots):
            y = top+n*136
            draw.text((20, y+49), angle+'°', '#ffb358', HEADING)
            draw.text((20, y+74), ('Antes','Ahora')[n], '#ddecfc', FONT)
            for j, phase in enumerate(PHASES):
                raw = frame(root, case+'-'+phase)
                if j == 0:
                    img.paste(raw.crop((0,32,192,160)), (129,y))
                close = raw.crop((72,80,120,112)).resize((192,128), Image.Resampling.NEAREST)
                img.paste(close, (324+195*j,y))
    img.save(OUT/(key+'.png'))


def main(old, current):
    OUT.mkdir(exist_ok=True)
    data = log(current)
    if log(old) != data:
        raise ValueError('Diferencias entre las dos versiones')
    fichas = [(int(p), name) for kind,p,name,*_ in data if kind == 'FICHA']
    cases = [row for row in data if row[0]=='CASO']
    assert [name for _,name in fichas] == [name for _,name,_ in CATALOGO]
    assert len(cases) == 540 and len({c[1] for c in cases}) == 540
    assert len({c[3] for c in cases}) == 95
    assert sum(int(c[14]) for c in cases) == 10 and sum(int(c[13]) for c in cases) == 290
    for page in sorted(set(p for p,_ in fichas)):
        for root, version in ((old,'antes'),(current,'ahora')):
            frame(root, f'tienda{page}').save(OUT/f'tienda{page:02d}-{version}.png')
    with (OUT/'casos.csv').open('w') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow('caso,nave,equipo,grados,x,y,giro,paso_uso,paso_fin,vecino_torreta,error_boca,carga,unidades,hierro'.split(','))
        writer.writerows(row[1:] for row in cases)
    groups = defaultdict(list)
    for row in cases:
        if float(row[7]):
            groups[(row[1].rsplit('-',1)[0], row[3], row[2])].append(row)
    assert len(groups)==24
    for (key, name, hull), rows in groups.items():
        assert {int(row[4]) for row in rows} == {0,45,90,180,270}
        panel((old,current), rows, key, name, hull)


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
