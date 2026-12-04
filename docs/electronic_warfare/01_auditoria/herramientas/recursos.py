#!/usr/bin/env python3
"""Lista referencias de imagen y audio. La validación nativa es autoritativa."""
import argparse
from collections import defaultdict
from pathlib import Path
import re

from auditar import csv_write, files, walk

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('repo',type=Path)
parser.add_argument('resources',type=Path)
parser.add_argument('out',type=Path)
args = parser.parse_args()
keys = {'sprite','thumbnail','landscape','portrait','scene','haze','flotsam sprite','flare sprite',
        'reverse flare sprite','steering flare sprite','hardpoint sprite','projectile sprite'}
images, sounds = defaultdict(list), defaultdict(list)
for source in (args.resources,args.repo):
    for folder,mapping,ext in (('images',images,{'.png','.jpg','.jpeg','.webp'}),
                               ('sounds',sounds,{'.ogg','.wav','.mp3','.flac'})):
        directory=source/folder
        for p in directory.rglob('*'):
            if p.is_file() and p.suffix.lower() in ext:
                relative=p.relative_to(directory)
                short=relative.stem.split('@',1)[0]
                if folder=='images':
                    short=re.sub(r'[-+~^=]\d*$','',short)
                else:
                    short=short.removesuffix('~')
                key=str(relative.with_name(short))
                mapping[key].append((source==args.repo,folder+'/'+str(relative)))
rows=[]
for node in files(args.repo,True):
    for ref, parents in walk(node):
        key,*args_=ref.t
        if not args_:
            continue
        is_sound = key=='sound' or key.endswith(' sound')
        if key not in keys and not is_sound:
            continue
        id_=args_[0]
        hits=(sounds if is_sound else images).get(id_,[])
        classification='Local' if any(local for local,_ in hits) else 'Endless Sky' if hits else 'Revisar manualmente'
        rows.append(dict(tipo='audio' if is_sound else 'imagen',clave=key,identificador=id_,origen=classification,
                         archivo=ref.site,contexto=' / '.join(' '.join(p.t[:2]) for p in parents),
                         rutas=' | '.join(sorted({p for _,p in hits}))))
csv_write(args.out,'referencias_recursos.csv',rows)
print(f'{len(rows)} referencias de imagen/audio')
