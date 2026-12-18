"""Comprueba datos, alcance, recursos y pares de resolución del arsenal."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess

from PIL import Image, ImageChops

from preparar import CLONES, DOCUMENTED, GENERIC, Plan, REPO, NAMESPACES

BASE = 'd80e31a9d809d1f9a4b54476cd6abd5cc9d78cef'


def require(valid, message):
    if not valid:
        raise ValueError(message)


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
                by_scale[frame['retina']][frame['index']] = (img.size, img.copy())
        for scale, frames in by_scale.items():
            require(not frames or sorted(frames) == list(range(len(frames))),
                    f'Secuencia no continua en {route}, @2x={scale}')
        lo, hi = by_scale[False], by_scale[True]
        if hi:
            require(lo.keys() == hi.keys() and all(hi[i][0] == tuple(x*2 for x in size) for i, (size, _) in lo.items()),
                    f'Par de resoluciones no coherente: {route}')
        if job['method'] == 'store':
            reduced = hi[0][1].resize(lo[0][0], Image.Resampling.LANCZOS)
            require(not ImageChops.difference(reduced, lo[0][1]).getbbox(alpha_only=False),
                    f'Miniaturas de resolución distinta: {route}')
    for namespace in NAMESPACES.values():
        path = repo/'images'/namespace
        for item in path.rglob('*'):
            require(not item.is_file() or item in rendered, f'Recurso adicional sin referencia: {item}')
    require(len(rendered) == sum(len(j['output']) for j in plan.jobs.values()),
            'Dos recursos comparten archivo de salida.')
    plan.print_summary()
    print(f'{len(rendered)} PNG comprobados. {len(data)} archivos originales de datos cotejados. '
          f'{len(plan.clones)} efectos clonados. 60/60 baterías sustituidas.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, required=True)
    parser.add_argument('--juego', type=Path, required=True)
    parser.add_argument('--repo', type=Path, default=REPO)
    args = parser.parse_args()
    validate(args.base, args.juego, args.repo)


if __name__ == '__main__':
    main()
