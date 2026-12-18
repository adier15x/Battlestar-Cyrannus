"""Proyectiles, iconos y efectos dibujados desde parámetros originales."""
import math

import numpy as np
from PIL import Image

from modelar import seed

PALETTE = {'Colonial': (255, 181, 77), 'Cylon': (244, 68, 62),
           'Industrial': (255, 201, 92), 'Independiente': (123, 216, 195)}


def field(size):
    w, h = size
    y, x = np.mgrid[:h, :w].astype(np.float32)
    return (x+.5-w*.5)/(w*.5), (y+.5-h*.5)/(h*.5)


def blend(img, mask, color):
    alpha = (np.clip(mask, 0, 1)*255).astype('uint8')
    layer = Image.new('RGBA', img.size, color)
    layer.putalpha(Image.fromarray(alpha))
    img.alpha_composite(layer)


def smooth(d, width):
    return np.clip(.5 - d/width, 0, 1)


def raster_round(size, job, frame):
    x, y = field(size)
    img = Image.new('RGBA', size)
    a = PALETTE[job['faction']]
    phase = frame % 4
    tip = -.72 - phase*.034
    blend(img, np.exp(-(x*x*7 + (y+.07)**2*2.7))*np.clip((.92-y)*.56, 0, .73), a)
    head = np.exp(-(((x)*3.9)**2 + ((y+.39)*4.3)**2))*.64
    tail = np.exp(-abs(x)*7)*smooth(tip-y, .20)*smooth(y-.64, .55)*np.clip(.93-y*.6, 0, 1)
    blend(img, np.maximum(head, tail), a)
    blend(img, np.exp(-((x*9)**2 + ((y+.36)*3.8)**2))*.94, (255, 239, 209))
    return img


def raster_beam(size, job, frame):
    x, y = field(size)
    img = Image.new('RGBA', size)
    key = job['old'].lower()
    color = (101, 251, 142) if 'green' in key else PALETTE[job['faction']]
    if 'red' in key:
        color = (255, 83, 65)
    if job['kind'] == 'mining':
        color = (120, 222, 244) if job['faction'] == 'Colonial' else (245, 96, 125)
    if job['kind'] == 'ion':
        color = (91, 200, 255) if job['faction'] == 'Colonial' else (236, 105, 252)
    phase = math.sin(frame*.89)
    length = smooth(abs(y)-(.86+.05*phase), .23)
    if job['kind'] == 'ion':
        length = np.exp(-y*y*2.6) * (1 - .23*np.cos(y*16+phase))
        x = x + np.sin(y*7+phase)*.065
    blend(img, np.exp(-x*x*5.6)*length*.73, color)
    core = (211, 249, 245)
    if 'dual' in key:
        x = abs(x)-.20
        if job['faction'] == 'Cylon' and 'red' in key:
            # Doble óptica con núcleo rubí claro y un borde discontinuo.
            length = length * (.89 + .11*np.cos(12*y+phase))
            core = (255, 205, 224)
    blend(img, np.exp(-x*x*91)*length*.93, core)
    return img


def missile(size, job, frame, icon=False):
    x, y = field(size)
    img = Image.new('RGBA', size)
    faction = job['faction']
    shield = job['warhead'] == 'shield'
    key = job['old'].lower()
    # Misma cabeza convexa y aletas cortas en el escudo, punta larga en el de casco.
    broad = .43 if shield else .30
    if any(s in key for s in ('hvy', 'torpedo', 'xl', 'nuc')):
        broad *= 1.18
    base = .69 if icon else .36
    waist = -.48 if shield else -.16
    y = y * (.92 if icon else 1.)
    interval = max(1, min(size))
    thickness = 2.5/interval
    finish = np.clip((y+.82)/(waist+.82), 0, 1)
    nose = broad * (np.sqrt(finish) if shield else finish)
    half = np.where(y < waist, nose, broad)
    wing = np.maximum(0., 1-abs((y-base+.15)/.20))*(.29 if shield else .36)
    body = smooth(np.maximum.reduce([abs(x)-half, -.82-y, y-base]), thickness)
    fin = smooth(np.maximum(abs(x)-half-wing, abs(y-(base-.15))-.22), thickness)
    tint = (95, 195, 238) if shield else (239, 117, 70)
    steel = (175, 192, 204) if faction == 'Cylon' else (150, 166, 171)
    if icon:
        steel = (193, 207, 221)
    if not icon:
        tail = smooth(base-y, .15) * np.exp(-((x*6.2)**2 + (y-base-.38)**2*4.5))
        blend(img, tail*(.57+.15*math.cos(frame*1.38)), PALETTE[faction])
        blend(img, tail*np.exp(-(x*9.)**2)*.86, (246, 229, 208))
    blend(img, fin, (61, 75, 87))
    blend(img, body, steel)
    blend(img, body * np.clip((x+.1)*1.6, 0, .49), (45, 53, 64))
    blend(img, body*smooth(abs(y-(-.36 if shield else -.10))-.085, thickness), tint)
    if shield:
        blend(img, body*smooth(abs(y+.17)-.045, thickness)*smooth(abs(x)-.19, thickness), tint)
    blend(img, body*smooth(abs(y-base+.04)-.075, thickness), (54, 62, 74))
    return img


def effect(size, job, phase):
    x, y = field(size)
    img = Image.new('RGBA', size)
    key = job['effect'].lower()
    color = PALETTE[job['faction']]
    if 'tractor' in key:
        # Cuerda de atracción. Los fotogramas desplazan los anillos hacia el emisor.
        row = y*9 + phase*TAUV
        filament = np.exp(-4.1*x*x)*smooth(abs(y)-.91, .19)
        loops = np.exp(-((np.sin(row)*2.7)**2 + ((abs(x)-.27)*4.8)**2))
        blend(img, (filament*.41+loops*.36)*smooth(abs(y)-.92, .19), (83, 188, 222))
        blend(img, filament*np.exp(-x*x*57)*.87, (172, 233, 247))
        return img
    if 'ion' in key or 'laser' in key or 'blaster' in key:
        color = (94, 197, 242) if job['faction'] != 'Cylon' else (254, 86, 114)
    if 'flash' in key:
        v = np.maximum(.18, .42-(y+.02)*.27)
        r = np.sqrt((x/v)**2 + ((y+.15)*1.25)**2)
        blend(img, smooth(r-.79, .58)*.71, color)
        blend(img, np.exp(-((x/(v*.35))**2 + ((y+.19)*3.1)**2)), (255, 244, 195))
        return img

    r = np.sqrt(x*x+y*y)
    theta = np.arctan2(y, x)
    k = seed(job['effect'])
    p = phase if job['frames'] > 1 else .32
    explosion = any(s in key for s in ('explosion', 'death', 'nuke', 'torpedo', 'rocket', 'missile'))
    spread = min(.86, .31+p*.61)
    ripples = .065*np.sin(theta*(5+k%7)+phase*5) + .042*np.sin(theta*14-phase*6)
    opacity = .93 * (1-p)**.66 if p < .997 else .008
    halo = np.exp(-((r-ripples)/(spread+.21))**2*2.8)*smooth(r-.94, .17)
    blend(img, halo*opacity*.76, color)
    plume = smooth(r+ripples-spread, .26)*np.maximum(.12, 1-r/(spread+.23))
    blend(img, plume*opacity, color)
    core = .18 + .18*explosion
    blend(img, np.exp(-((r+ripples*.18)/(core+phase*.10))**2)*opacity*.99, (255, 241, 208))
    rays = np.abs(np.sin(theta*(4+k%5) + (k % 37)*.2))
    filaments = np.exp(-(rays*8)**2)*smooth(r-(spread+.12*np.sin(theta*7)), .20)
    blend(img, filaments*opacity*.77, tuple((v+255)//2 for v in color))
    return img


TAUV = math.tau


def draw(job, size, frame, index):
    method = job['method']
    if method == 'round':
        return raster_round(size, job, frame)
    if method == 'beam':
        return raster_beam(size, job, frame)
    if method == 'missile':
        return missile(size, job, frame)
    if method == 'icon':
        return missile(size, job, frame, icon=True)
    if method == 'effect':
        return effect(size, job, index/max(1, job['frames']-1))
    raise ValueError(method)
