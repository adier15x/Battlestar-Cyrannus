"""Comprueba datos, alcance, recursos y pares de resolución del arsenal."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image, ImageChops

from montajes import LASER_SIZES
from preparar import CLONES, DOCUMENTED, GENERIC, Plan, REPO, NAMESPACES

BASE = 'd80e31a9d809d1f9a4b54476cd6abd5cc9d78cef'


def require(valid, message):
    if not valid:
        raise ValueError(message)



def check_silhouettes(mounts):
    signatures = {}
    family_widths = {}
    for job, image in mounts:
        label = job['chassis']
        pixels = np.asarray(image)
        lit = pixels[:, :, 3] >= 128
        height, width = lit.shape
        signature = (lit.shape, lit.tobytes())
        require(signature not in signatures, f'Contorno 1× duplicado: {label} y {signatures.get(signature)}')
        signatures[signature] = label
        if job['kind'] == 'ballistic':
            columns = np.flatnonzero(lit.any(axis=0))
            family_widths.setdefault((job['faction'], job['heavy']), []).append(columns[-1]-columns[0]+1)
        origin_x, origin_y = width/2+job['offset'][0], height/2-job['offset'][1]
        x, y = int(origin_x), int(origin_y)
        require(0 <= x < width and 0 <= y < height, f'Origen físico fuera del lienzo: {label}')
        # El origen está expresado en bordes de píxeles. Se mide contra
        # centros de píxel con alfa suficiente para incluir el antialias.
        yy, xx = np.nonzero(pixels[:, :, 3] >= 96)
        distance = np.hypot(xx+.5-origin_x, yy+.5-origin_y).min()
        require(distance <= 1.25, f'Origen físico a {distance:.2f} px de la pieza: {label}')
        if job['kind'] == 'missile' or (job['kind'] == 'ballistic' and job['heavy']):
            luma = pixels[y, x, :3].mean()
            rim = pixels[max(0, y-2):y+3, max(0, x-2):x+3, :3].mean(axis=2).max()
            require(luma < 70 and rim-luma >= 23, f'Boca sin contraste en el origen físico: {label}')
        if job['old'] == 'hardpoint/quad blaster turret':
            require(lit.sum() <= 180, f'Protección excesiva en el R4: {lit.sum()} píxeles')
    for faction in {key[0] for key in family_widths}:
        require(min(family_widths[faction, True]) > max(family_widths[faction, False]),
                f'Las baterías pesadas y medias tienen anchuras solapadas: {faction}')


def check_premium(stores):
    parts = {}
    for job, image in stores:
        if job['kind'] == 'ballistic' and not job['fixed']:
            parts.setdefault(job['chassis'], {})[job['premium']] = image
    for chassis, pair in parts.items():
        if True in pair:
            diff = ImageChops.difference(pair[False].convert('RGB'), pair[True].convert('RGB'))
            changed = np.asarray(diff).max(axis=2) >= 24
            require(changed.sum() >= 650, f'Guías de retroceso -P poco legibles: {chassis}')


def validate(base, game, repo):
    sha = subprocess.check_output(['git', '-C', str(base), 'rev-parse', 'HEAD'], text=True).strip()
    require(sha == BASE, f'SHA base inesperado {sha}')
    plan = Plan(base, game).make()

    data = {p.relative_to(base) for p in (base/'data').rglob('*') if p.is_file()}
    proposed = {p.relative_to(repo) for p in (repo/'data').rglob('*') if p.is_file()}
    require(proposed == data | {CLONES}, f'Archivos inesperados en data/: {proposed ^ (data | {CLONES})}')
    for path in sorted(data):
        expected = plan.patched(path) if path in plan.edits else (base/path).read_bytes()
        require((repo/path).read_bytes() == expected, f'Alteración fuera de las rutas previstas: {path}')
    require((repo/CLONES).read_bytes() == plan.clone_text(),
            'Las copias de efectos difieren de los parámetros de origen.')
    priorities = Counter(i['ruta_anterior'] for i in plan.inventory if i['ruta_anterior'] in GENERIC
                         and i['ruta_nueva'] != i['ruta_anterior'])
    require(priorities == {'hardpoint/ballistic': 36, 'hardpoint/javelin turret': 24},
            f'Cobertura de baterías inválida: {priorities}')
    for route in DOCUMENTED:
        for _, path, _ in plan.res.get(route).values():
            relative = path.relative_to(base)
            require((repo/relative).read_bytes() == path.read_bytes(), f'Cambió el arte documentado {route}')

    manifest = json.loads((repo/'docs/arsenal_propio/recursos.json').read_text())
    expected = json.loads(json.dumps(plan.jobs, ensure_ascii=False))
    require(manifest == expected, 'El manifiesto difiere del plan calculado a partir de la base.')
    rendered = set()
    mounts, stores = [], []
    opaque_full = []
    for route, job in plan.jobs.items():
        by_scale = {False: {}, True: {}}
        for frame in job['output']:
            path = repo/'images'/f"{route}{frame['suffix']}.png"
            require(path.is_file(), f'Falta {path}')
            rendered.add(path)
            with Image.open(path) as img:
                require(img.mode == 'RGBA' and img.size == tuple(frame['size'])
                        and 'srgb' in img.info and img.getbbox(),
                        f'PNG sin color/alpha válido o dimensiones incorrectas: {path}')
                lo_alpha, hi_alpha = img.getchannel('A').getextrema()
                if lo_alpha:
                    opaque_full.append((route, lo_alpha))
                require(hi_alpha > 0, f'PNG con alfa vacío: {path}')
                if job['method'] in {'mount', 'store'}:
                    require(lo_alpha == 0, f'Falta transparencia efectiva: {path}')
                by_scale[frame['retina']][frame['index']] = (img.size, img.copy())
        for scale, frames in by_scale.items():
            require(not frames or sorted(frames) == list(range(len(frames))),
                    f'Secuencia no continua en {route}, @2x={scale}')
        lo, hi = by_scale[False], by_scale[True]
        if hi:
            require(lo.keys() == hi.keys() and all(hi[i][0] == tuple(x*2 for x in size) for i, (size, _) in lo.items()),
                    f'Par de resoluciones no coherente: {route}')
        if job['method'] == 'mount':
            mounts.append((job, lo[0][1]))
        if job['method'] == 'store':
            stores.append((job, lo[0][1]))
            reduced = hi[0][1].resize(lo[0][0], Image.Resampling.LANCZOS)
            require(not ImageChops.difference(reduced, lo[0][1]).getbbox(alpha_only=False),
                    f'Miniaturas de resolución distinta: {route}')
    check_silhouettes(mounts)
    check_premium(stores)
    for namespace in NAMESPACES.values():
        path = repo/'images'/namespace
        for item in path.rglob('*'):
            require(not item.is_file() or item in rendered, f'Recurso adicional sin referencia: {item}')
    require(len(rendered) == sum(len(j['output']) for j in plan.jobs.values()),
            'Dos recursos comparten archivo de salida.')
    print(f'Fotogramas sin alfa cero (efectos/proyectiles): {len(opaque_full)}')
    plan.print_summary()
    print(f'{len(rendered)} PNG comprobados. {len(data)} archivos originales de datos cotejados. '
          f'{len(plan.clones)} efectos clonados. 60/60 baterías sustituidas. '
          f'{len(mounts)} contornos distintos a 1×.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, required=True)
    parser.add_argument('--juego', type=Path, required=True)
    parser.add_argument('--repo', type=Path, default=REPO)
    args = parser.parse_args()
    validate(args.base, args.juego, args.repo)


if __name__ == '__main__':
    main()
