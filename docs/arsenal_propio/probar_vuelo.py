"""Vuela cascos de fábrica en Endless Sky 0.11.4 y captura su framebuffer."""
import argparse
import os
from pathlib import Path
import runpy
import subprocess
from threading import Thread
from tempfile import mkdtemp

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
INTEGRATION = runpy.run_path(str(REPO/'docs/combat_evolution/comprobar_motor.py'))
HULLS = {
    'colonial-escolta': ('Colonial Maul', 'Saber Medium Cannon Battery'),
    'colonial-capital': ('Colonial Jotunn', 'Talon Heavy Cannon Battery'),
    'cylon-escolta': ('Cylon Wraith', 'Mauler Medium Cannon Battery'),
    'cylon-capital': ('Cylon Jormung', 'Eradicator Heavy Cannon Battery'),
    'industrial': ('Colonial Miner', 'Mole Industrial Medium Cannon Battery'),
    'mineria': ('BSG Colonial Ore Miner', 'BC col Mining Laser Turret'),
}


def controls(command, duration):
    return (f'\t\tinput\n\t\t\tcommand {command}\n' if command
            else '\t\tinput\n')*duration


def fixture(hull, gun):
    return INTEGRATION['PORT'] + INTEGRATION['starting']([hull]) + f"""
test "Arsenal vuelo"
\tstatus active
\tsequence
{INTEGRATION['START_AND_DEPART']}\t\tassert
\t\t\t"flagship model: {hull}" == 1
\t\t\t"outfit (flagship installed): {gun}" > 0
\t\tinput
\t\t\tkey d
\t\tlabel "esperar despegue"
\t\tbranch "esperar despegue"
\t\t\t"flagship landed" == 1
\t\tdebug "ARSENAL_DESPEGUE {hull}"
{controls('', 2)}\t\tdebug "ARSENAL_GIRO"
{controls('left', 3)}\t\tdebug "ARSENAL_FUEGO_IZQUIERDA"
{controls('primary', 3)}\t\tdebug "ARSENAL_GIRO_DERECHA"
{controls('right', 3)}\t\tdebug "ARSENAL_FUEGO_DERECHA"
{controls('primary', 3)}\t\tdebug "ARSENAL_VUELO_OK {hull}"
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=REPO)
    parser.add_argument('--juego', type=Path, required=True)
    parser.add_argument('--codigo-motor', type=Path, required=True)
    parser.add_argument('--salida', type=Path, required=True)
    parser.add_argument('caso', choices=HULLS)
    args = parser.parse_args()
    args.salida.mkdir(parents=True, exist_ok=True)
    cfg = Path(mkdtemp(prefix=args.caso+'-', dir=args.salida))
    plugins = cfg/'plugins'
    plugins.mkdir()
    (plugins/'Battlestar-Cyrannus').symlink_to(args.repo.resolve(), target_is_directory=True)
    test = plugins/'PruebaArsenal'/'data'
    test.mkdir(parents=True)
    (test/'arsenal.txt').write_text(fixture(*HULLS[args.caso]))
    preferences = (args.codigo_motor/'tests/integration/config/preferences.txt').read_text()
    (cfg/'preferences.txt').write_text(preferences + '\n"window size" 960 672\n"view zoom" 6\n')
    frames = cfg/'frames'
    frames.mkdir()
    lib = cfg/'capturar.so'
    subprocess.run(['cc', '-O2', '-fPIC', '-shared', '-o', lib, HERE/'capturar.c', '-ldl'], check=True)
    env = dict(os.environ, SDL_VIDEODRIVER='offscreen', ALSOFT_DRIVERS='null',
               LIBGL_ALWAYS_SOFTWARE='1', LP_NUM_THREADS='2', XDG_CACHE_HOME=str(cfg/'cache'),
               LD_PRELOAD=str(lib), ARSENAL_FRAMES=str(frames))
    cmd = [args.juego/'AppRun', '-r', args.juego, '-c', cfg, '--rng-seed', '42',
           '--tq-threads', '2', '--test', 'Arsenal vuelo', '--debug']
    with subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) as run:
        def monitor():
            with (cfg/'motor.log').open('w') as f:
                for line in run.stdout:
                    f.write(line)
                    if line.startswith('ARSENAL_'):
                        mark = line.split()[0].lower().removeprefix('arsenal_')
                        (frames/mark).touch()
        collector = Thread(target=monitor)
        collector.start()
        try:
            run.wait(timeout=160)
        except subprocess.TimeoutExpired:
            run.kill()
            run.wait()
            raise
        finally:
            collector.join()
    log = (cfg/'motor.log').read_text()
    print(cfg)
    print("\n".join(l for l in log.splitlines() if "ARSENAL_" in l or "error" in l.lower()))
    if run.returncode != 0 or 'ARSENAL_VUELO_OK' not in log or not list(frames.glob('*.ppm')):
        raise RuntimeError('Prueba de vuelo o captura incompleta')


if __name__ == '__main__':
    main()
