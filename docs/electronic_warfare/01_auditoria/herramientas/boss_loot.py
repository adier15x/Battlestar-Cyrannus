#!/usr/bin/env python3
"""Genera el catálogo de Boss Loot a partir de archivos del commit citado."""
import argparse
from collections import defaultdict
from pathlib import Path
import re
import subprocess

from auditar import Outfit, csv_write, dumped, first, parse

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('upstream', type=Path, help='data/, revision.txt y arbol.tsv del mismo commit')
parser.add_argument('cyrannus', type=Path)
parser.add_argument('salida', type=Path)
args = parser.parse_args()
commit = (args.upstream/'revision.txt').read_text().strip()
prefix = 'myplugins/boss.loot/'
link = f'https://github.com/zuckung/endless-sky-plugins/blob/{commit}/{prefix}'
upstream = {}
for line in (args.upstream/'arbol.tsv').read_text().splitlines():
    path, sha, size = line.split('\t')
    if not path.startswith(prefix):
        continue
    upstream[path.removeprefix(prefix)] = (sha, int(size))
raw = subprocess.check_output(['git','-C',str(args.cyrannus),'ls-files','-s','images'], text=True)
local = defaultdict(list)
for line in raw.splitlines():
    meta, path = line.split('\t',1)
    local[meta.split()[1]].append(path)
images = defaultdict(list)
for path, (sha, size) in upstream.items():
    if path.startswith('images/'):
        ident = re.sub(r'(@2x)?\.[^.]+$', '', path).removeprefix('images/')
        images[ident].append(path)
rows = []
for file in sorted((args.upstream/'data').glob('*.txt')):
    for n in parse(file, args.upstream, False):
        if n.t[0] != 'outfit' or len(n.t)<2:
            continue
        outfit = Outfit()
        outfit.load(n.children)
        ident = n.t[1]
        title = first(n,'display name',ident)
        sprite = first(n,'thumbnail')
        prefixes = ('Helix', 'Grav', 'Voidstream', "Spa'ark", 'Dimensional')
        family = next((f for f in prefixes if title.lower().startswith(f.lower())), '')
        if family:
            policy = 'Referencia de atributo y posible referencia gráfica; revisar trazabilidad'
        elif re.search(r'(?i)nanite|^dun1_key|verdanite|\bT[123]\b',title) or 'dun.weapons(T' in n.site:
            policy = 'Excluido del alcance EW02 por progresión, moneda, llave o arma por niveles'
        else:
            policy = 'Revisión de función y licencia antes de reutilizar'
        rows.append(dict(tipo='Outfit',id=ident,nombre=title,familia=family,categoria=first(n,'category'),
                         atributos=dumped(outfit.use_stats()),arma=dumped(outfit.weapon),
                         licencias=dumped(sorted(outfit.licenses)),
                         dependencias=dumped([c.t for c in n.children if c.t[0] in ('ammo','linked')]),
                         imagen_1x=' | '.join(p for p in images.get(sprite,[]) if '@2x' not in p),
                         imagen_2x=' | '.join(p for p in images.get(sprite,[]) if '@2x' in p),
                         referente=policy,
                         fuente=link+n.site.rsplit(':',1)[0]+ '#L'+n.site.rsplit(':',1)[1],
                         coincidencia_local=' | '.join(sorted({x for p in images.get(sprite,[]) for x in local[upstream[p][0]]}))))
for ident, paths in sorted(images.items()):
    for path in sorted(paths):
        sha,size = upstream[path]
        rows.append(dict(tipo='Gráfico',id=ident,nombre=Path(path).name,categoria=path.split('/')[1],
                         imagen_1x=path if '@2x' not in path else '',
                         imagen_2x=path if '@2x' in path else '',
                         referente='Inventario de ruta y resolución relativa. Derechos y autoría a confirmar por archivo.',
                         fuente=link+path,coincidencia_local=' | '.join(sorted(local[sha])),sha_blob=sha,bytes=size))
csv_write(args.salida,'catalogo_boss_loot.csv',rows)
print(f'{len(rows)} filas (outfits e imágenes)')
