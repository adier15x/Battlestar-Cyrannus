"""Diagnóstico de textura. Sin capturas ni escritura de arte de referencia."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image

from cenital import PILOTOS, SEGUNDA, TERCERA, CUARTA, QUINTA, SEXTA

parser = argparse.ArgumentParser(description=__doc__)
seleccion = parser.add_mutually_exclusive_group()
seleccion.add_argument('--tercera', dest='serie', action='store_const', const=TERCERA)
seleccion.add_argument('--cuarta', dest='serie', action='store_const', const=CUARTA)
seleccion.add_argument('--quinta', dest='serie', action='store_const', const=QUINTA)
seleccion.add_argument('--sexta', dest='serie', action='store_const', const=SEXTA)
parser.add_argument('base', type=Path)
parser.add_argument('propuesta', type=Path)
parser.add_argument('referencias', nargs='*', type=Path)
args = parser.parse_args()
base, new = args.base, args.propuesta
cases = []
models = args.serie or SEGUNDA
if args.referencias:
    if len(args.referencias) != 4 or args.serie:
        parser.error('La primera serie requiere ES RUMSKIB ZOURA PIRATE sin selector de serie')
    models = PILOTOS
    es, rum, zoura, pirate = args.referencias
    cases = [(es, n+' turret') for n in ('proton','heavy laser','quad blaster','mining laser')]
    cases += [(rum,'gat turret single'),(rum,'gat turret triple'),(es,'gat turret hardpoint'),
              (zoura,'covalent proton turret'), (pirate,'javelin turret'), (pirate,'barrage turret')]
for root in [base, new]:
    for model in models:
        key = model.lower().replace(' ', '_').replace('-', '_').replace('(', '_').replace(')', '')
        cases.append((root, 'cyrannus/'+key))


def luma(pic):
    return np.asarray(pic, dtype=float)[...,:3] @ np.array([.2126, .7152, .0722])


def hull(stem, scale, port):
    im = Image.open(new/'images/ship'/f'{stem}.png').convert('RGBA')
    im = im.resize(tuple(round(scale*n) for n in im.size), Image.Resampling.LANCZOS)
    cx, cy = (round(n/2+v) for n, v in zip(im.size, port))
    return im, cx, cy


hulls = [hull('cyrannus_halberd_new', 1.471861, (-28.0813, -32.8833)),
         hull('bsg_user_glaive', .84399, (0, -12.65985))]
labels = 'halberd,glaive'
if args.serie is QUINTA:
    hulls = [hull('bsg_aesir', .971524, (1.9017, -219.9543)),
             hull('bsg_vanir_author', .940439, (-50.7837, -238.3622))]
    labels = 'aesir,vanir'
if args.serie is SEXTA:
    hulls = [hull('bsg_battlestar', 1.257143, (-42.7429, -253.9429)),
             hull('bsg36_agffa_providencecruiserdreadnought', .25570766, (-30.557065,415.908509))]
    labels = 'battlestar,minerva'
print(f'archivo,ancho,alto,silueta_x,silueta_y,fila,libre,ancho_mediano,{labels},radio_juego')
for root, stem in cases:
    im = Image.open(root/'images'/f'hardpoint/{stem}.png').convert('RGBA')
    w, h = im.size
    a = np.asarray(im)[...,3] >= 128
    y, x = np.where(a)
    width = np.bincount(y, minlength=h)
    front = y.min()
    shoulder = np.flatnonzero(width >= width.max()*.60)[0]
    delta = []
    for bg, cx, cy in hulls:
        l, t = cx-w//2, cy-h//2
        patch = bg.crop((l,t,l+w,t+h))
        diff = abs(luma(Image.alpha_composite(patch, im))-luma(patch))
        delta.append(round(diff[a].mean(), 1))
    radius = np.hypot(abs(x+.5-w/2)+.5,abs(y+.5-h/2)+.5).max()/2
    print(','.join(map(str, [stem,w,h,np.ptp(x)+1,np.ptp(y)+1,front,shoulder-front,
                            np.median(width[front:shoulder]) if shoulder > front else '',*delta,round(radius,2)])))
