"""Compra e instala la Talon y carga una partida guardada en la revisión base."""
import argparse
import os
from pathlib import Path
import subprocess
from tempfile import mkdtemp

from probar_vuelo import INTEGRATION, REPO


def fixture(save_path):
    old_test = (REPO/'docs/electronic_warfare/02_implementacion/pruebas/tienda.txt').read_text()
    start = old_test[old_test.index('test-data "EW02 Fixture Licensed"'):
                     old_test.index('test-data "EW02 Fixture Legacy"')]
    actual_save = ''.join('\t\t'+line+'\n' for line in save_path.read_text().splitlines() if line)
    port = INTEGRATION['PORT']
    return port + """outfitter "EW02 Fixture Shop"
\t"Talon Heavy Cannon Battery"

planet "EW02 Fixture Port"
\tlandscape "land/desert0"
\tport
\t\tservices all
\toutfitter "EW02 Fixture Shop"

system "EW02 Fixture System"
\tpos 50000 50000
\thabitable 1000
\tgovernment Republic
\tobject "EW02 Fixture Port"
\t\tsprite "planet/earth"
\t\tdistance 800
\t\tperiod 500

""" + start + """
test "Arsenal tienda"
\tstatus active
\tsequence
\t\tinject "EW02 Fixture Licensed"
\t\tinput
\t\t\tkey l
\t\tinput
\t\t\tkey l
\t\tassert
\t\t\t"outfit (flagship installed): Talon Heavy Cannon Battery" == 0
\t\tinput
\t\t\tkey o
\t\tinput
\t\t\tkey Right
\t\tinput
\t\t\tkey b
\t\tassert
\t\t\t"outfit (flagship installed): Talon Heavy Cannon Battery" == 1
\t\tdebug "ARSENAL_COMPRA_OK"

test "Arsenal partida anterior"
\tstatus active
\tsequence
\t\tinject "Arsenal partida de la base"
\t\tinput
\t\t\tkey l
\t\tinput
\t\t\tkey l
\t\tassert
\t\t\t"flagship model: Colonial Jotunn" == 1
\t\t\t"outfit (flagship installed): Talon Heavy Cannon Battery" == 6
\t\tdebug "ARSENAL_PARTIDA_ANTERIOR_OK"

test-data "Arsenal partida de la base"
\tcategory savegame
\tcontents
""" + actual_save


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', type=Path, default=REPO)
    p.add_argument('--juego', type=Path, required=True)
    p.add_argument('--codigo-motor', type=Path, required=True)
    p.add_argument('--partida', type=Path, required=True)
    p.add_argument('--salida', type=Path, required=True)
    args = p.parse_args()
    args.salida.mkdir(parents=True, exist_ok=True)

    for case, marker in [('tienda', 'COMPRA'), ('partida anterior', 'PARTIDA_ANTERIOR')]:
        cfg = Path(mkdtemp(prefix=marker.lower()+'-', dir=args.salida))
        plugins = cfg/'plugins'
        plugins.mkdir()
        (plugins/'Battlestar-Cyrannus').symlink_to(args.repo.resolve(), target_is_directory=True)
        test = plugins/'PruebaArsenal'/'data'
        test.mkdir(parents=True)
        (test/'arsenal.txt').write_text(fixture(args.partida))
        prefs = args.codigo_motor/'tests/integration/config/preferences.txt'
        (cfg/'preferences.txt').write_bytes(prefs.read_bytes())
        env = dict(os.environ, SDL_VIDEODRIVER='offscreen', ALSOFT_DRIVERS='null',
                   LIBGL_ALWAYS_SOFTWARE='1', LP_NUM_THREADS='2', XDG_CACHE_HOME=str(cfg/'cache'))
        cmd = [args.juego/'AppRun', '-r', args.juego, '-c', cfg, '--tq-threads', '2',
               '--test', 'Arsenal '+case, '--debug']
        with (cfg/'motor.log').open('w') as output:
            subprocess.run(cmd, stdout=output, stderr=subprocess.STDOUT, env=env,
                           timeout=115, check=True)
        if f'ARSENAL_{marker}_OK' not in (cfg/'motor.log').read_text():
            raise RuntimeError(f'El motor no confirmó {case} · {cfg}')
        print(f'ARSENAL_{marker}_OK {cfg}', flush=True)


if __name__ == '__main__':
    main()
