"""Conserva fotogramas de OpenGL y compone láminas anotadas a partir de ellos."""
import argparse
import csv
import hashlib
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

from laminas import label


def image_at(root, name):
    return Image.open(root/f'{name}.ppm').convert('RGB')


def panel(page, frame, x, y, width, height):
    bg = frame.getpixel((0,0))
    content = ImageChops.difference(frame, Image.new('RGB', frame.size, bg)).getbbox()
    if content is not None:
        left, top, right, bottom = content
        cx, cy = (left+right)//2, (top+bottom)//2
        frame = frame.crop((cx-width//2, cy-height//2, cx+width//2, cy+height//2))
    else:
        frame = Image.new('RGB', (width,height), bg)
    page.paste(frame, (x,y))


def copy_frame(source, name, out):
    image_at(source, name).save(out/f'{name}.png', optimize=True)


def mining(path, out):
    figures = ('00-veta','01-impacto','02-rotura','03-bultos','04-bodega')
    page = Image.new('RGB', (1130, 753), '#1c2837')
    draw = ImageDraw.Draw(page)
    label(draw, (14,9), 'Extracción y recogida · fotogramas del motor 0.11.4', 22)
    label(draw, (14,36), 'Semilla 42 · zoom 1,45 · recorte a escala del framebuffer · bodega medida en el registro', 13)
    for row, (faction, mode) in enumerate((('colonial','manual'),('colonial','remos'),
                                           ('cylon','manual'),('cylon','remos'))):
        for col, stage in enumerate(figures):
            name = f'{faction}-42-{mode}-1-{stage}'
            x, y = 10 + 224*col, 60 + 172*row
            frame = image_at(path, name)
            panel(page, frame, x, y+18, 214, 146)
            label(draw, (x+2,y), f'{faction.title()} · {mode} · {stage[3:]}', 12)
            if mode == 'remos':
                copy_frame(path, name, out/'raw')
    page.save(out/'mineria.png')


def combat(normal, current, reviewed, out):
    rows = (
        ('P02', 'BC Cylon Dual · Wraith'), ('P38', 'G2Dual · Maul'),
        ('P45', 'R2 · Maul'), ('P46', 'R2Dual · Maul'), ('P47', 'R2Heavy · Maul'),
        ('P48', 'R4Dual · Jotunn'), ('P09', 'Thunderbolt Hull · Battlestar'),
        ('P33', 'Saturation XL Hull · Basestar'),
    )
    page = Image.new('RGB', (1260, 75+148*len(rows)), '#1c2837')
    draw = ImageDraw.Draw(page)
    label(draw, (13,10), 'Montaje en vuelo · antes, después y escala normal', 22)
    label(draw, (13,37), 'Lectura del disparo en OpenGL · recortes a escala del framebuffer', 13)
    cols = ((reviewed,'d67592b · 1,7 · rumbo 0°','0','01-disparo'),
            (current,'Candidata · 1,7 · rumbo 0°','0','01-disparo'),
            (normal,'Candidata · 1,0 · rumbo 0°','0','01-disparo'),
            (current,'Candidata · 1,7 · rumbo 45° · impacto','45','02-impacto'))
    for i, (_, legend, _, _) in enumerate(cols):
        label(draw, (14+310*i,58), legend, 13)
    for row, (tag, name) in enumerate(rows):
        top = 75+148*row
        label(draw, (16,top), name, 13)
        for col,(source, _, heading, suffix) in enumerate(cols):
            key = f'{tag}-{heading}-{suffix}'
            panel(page, image_at(source,key), 12+310*col, top+19, 300, 123)
            if tag in {'P02','P48'} and col == 1:
                copy_frame(source, key, out/'raw')
    page.save(out/'facciones-vuelo.png')


def index(path, log, out):
    rows = []
    marker = {}
    for line in log.read_text().splitlines():
        row = line.split(',')
        if row[0] != 'FRAME':
            continue
        name = row[1]
        if name in marker:
            raise ValueError(f'Marca duplicada: {name}')
        marker[name] = row[2:]
    files = {p.stem for p in path.glob('*.ppm')}
    if files != set(marker):
        raise ValueError(f'Los archivos y marcas difieren: {files ^ set(marker)}')
    for name, fields in sorted(marker.items()):
        rows.append((name, *fields, hashlib.sha256((path/f'{name}.ppm').read_bytes()).hexdigest()))
    with out.open('w', newline='') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(('caso_rumbo_fase','tick','zoom','ancho','alto','sha256_ppm'))
        writer.writerows(rows)
    return files


def check_phases(files, modes, out):
    missing = 0
    with out.open('w', newline='') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(('serie','caso','rumbo','fase','estado'))
        for mode, table in modes.items():
            for tag, _, outfit, kind in csv.reader(table.read_text().splitlines(), delimiter='\t'):
                if kind == 'tractor':
                    phases = ('00-reposo','01-giro','02-recogida')
                else:
                    phases = ('00-reposo','01-disparo','02-impacto','03-recarga')
                    if kind == 'missile' or outfit.endswith(('(Shield)', '(Hull)')):
                        phases += ('04-reabastecido',)
                for heading in (0,90,180,270,45):
                    for phase in phases:
                        found = f'{tag}-{heading}-{phase}' in files[mode]
                        missing += not found
                        writer.writerow((mode,tag,heading,phase,'APROBADO' if found else 'NO EJECUTADO'))
    return missing


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('raiz', type=Path, help='Directorio temporal con capturas PPM y evidencia por estado')
    p.add_argument('salida', type=Path)
    a = p.parse_args()
    (a.salida/'raw').mkdir(parents=True, exist_ok=True)
    sources = {'capturas-mina-final': ('candidata','mineria-visual'),
               'capturas-combate-normal': ('candidata','combate-normal'),
               'capturas-zoom-revisado': ('revisado','combate-zoom'),
               'capturas-zoom-candidata': ('candidata','combate-zoom')}
    names = {}
    for src, (state, log) in sources.items():
        names[src] = index(a.raiz/src, a.raiz/'evidencia'/state/f'{log}.log', a.salida/f'{src}.csv')
    modes = {'capturas-combate-normal': a.raiz/'casos-definitivos.tsv',
             'capturas-zoom-candidata': a.raiz/'casos-zoom.tsv',
             'capturas-zoom-revisado': a.raiz/'casos-zoom.tsv'}
    missing = check_phases(names, modes, a.salida/'cobertura.csv')
    mining(a.raiz/'capturas-mina-final', a.salida)
    combat(a.raiz/'capturas-combate-normal', a.raiz/'capturas-zoom-candidata',
           a.raiz/'capturas-zoom-revisado', a.salida)
    if missing or len(names['capturas-mina-final']) != 60:
        raise SystemExit(f'Fases sin verificar: {missing} en combate; se esperaban 60 en minería.')
