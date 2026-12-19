"""Ejecuta la CLI oficial o un banco de auditoría en un perfil descartable."""
import argparse
import csv
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('repo', type=Path)
    p.add_argument('juego', type=Path)
    p.add_argument('salida', type=Path)
    p.add_argument('--banco', type=Path)
    p.add_argument('--original', type=Path)
    p.add_argument('--casos', type=Path)
    p.add_argument('--capturas', type=Path)
    p.add_argument('--zoom', type=float)
    p.add_argument('--semilla', type=int)
    p.add_argument('--tienda', action='store_true')
    a = p.parse_args()
    out = a.salida.resolve()
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='cyrannus-auditoria-') as temp:
        profile = Path(temp)
        plugins = profile/'plugins'
        plugins.mkdir()
        (plugins/'Battlestar-Cyrannus').symlink_to(a.repo.resolve(), target_is_directory=True)
        env = dict(os.environ, SDL_VIDEODRIVER='offscreen', ALSOFT_DRIVERS='null', LIBGL_ALWAYS_SOFTWARE='1',
                   LP_NUM_THREADS='2', XDG_CACHE_HOME=str(profile/'cache'))
        def run(name, exe, args=(), options=None):
            with (out/f'{name}.log').open('wb') as stdout, (out/f'{name}.err').open('wb') as stderr:
                result = subprocess.run((exe, '-r', a.juego, '-c', profile, *args),
                                        env=env | (options or {}), stdout=stdout, stderr=stderr)
            return name, result.returncode
        official = a.juego/'AppRun'
        calling = (('parse', ('--parse-assets',)), ('armas', ('--weapons',)),
                   ('naves', ('--ships','--loaded','--variants')))
        results = [run(name, official, ('--tq-threads','2',*args)) for name, args in calling]
        if a.original:
            results.append(run('ensayos-22', a.original))
        if a.banco:
            fixture = plugins/'ZZArsenalAuditoria'/'data'
            fixture.mkdir(parents=True)
            shutil.copy2(HERE/'fixtures/campo.txt', fixture)
            if a.tienda:
                save = out/'Arsenal auditoria.txt'
                results.append(run('tienda-final', a.banco, options={'ARSENAL_TIENDA': str(save)}))
                if results[-1][1] == 0:
                    results.append(run('reapertura', a.banco, options={'ARSENAL_RECARGAR': str(save)}))
            else:
                options = {}
                if a.casos:
                    options['ARSENAL_COMBATE'] = str(a.casos.resolve())
                if a.capturas:
                    options['ARSENAL_CAPTURAS'] = str(a.capturas.resolve())
                if a.zoom is not None:
                    options['ARSENAL_ZOOM'] = str(a.zoom)
                if a.semilla is not None:
                    options['ARSENAL_SEMILLA'] = str(a.semilla)
                name = 'combate-final' if a.casos else 'mineria'
                results.append(run(name, a.banco, options=options))
        with (out/'retornos.csv').open('w', newline='') as file:
            csv.writer(file, lineterminator='\n').writerows(results)
    return int(any(code for _, code in results))


if __name__ == '__main__':
    raise SystemExit(main())
