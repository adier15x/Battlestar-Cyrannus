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
    'laser-colonial': ('Colonial Freighter', 'R2Dual Laser Turret'),
    'laser-cylon': ('Cylon Freighter', 'BC Cylon Dual Laser Turret'),
    'thunderbolt': ('Arsenal Thunderbolt', 'Colonial HD-M50 Thunderbolt Battery (Shield)'),
    'saturation': ('Cylon Basestar', 'Cylon Saturation XL Battery (Shield)'),
    'remos': ('Arsenal Remos', 'BSG Industrial Torreta tractora de estiba Remos'),
}


def controls(command, duration):
    return (f'\t\tinput\n\t\t\tcommand {command}\n' if command
            else '\t\tinput\n')*duration


def test_loadout(repo, hull, gun):
    """Coloca piezas de tienda en una copia del casco para el ensayo."""
    if hull == 'Arsenal Remos':
        path, model, original = 'industry_ships.txt', 'Colonial Miner', 'Mole Industrial Medium Cannon Battery'
        old_count = 1
    elif hull == 'Arsenal Thunderbolt':
        path, model, original = 'flotas_bsgo.txt', 'Colonial Jotunn', 'Talon Heavy Cannon Battery'
        old_count = 6
    else:
        return ''
    lines = (repo/'data'/path).read_text().splitlines()
    first = lines.index(f'"ship" "{model}"')+1
    last = next(i for i in range(first, len(lines)) if lines[i] and not lines[i][0].isspace())
    lines = lines[first:last]
    port = next(i for i, line in enumerate(lines) if line.startswith('\t"turret"') and line.endswith(f'"{original}"'))
    lines[port] = lines[port].replace(original, gun)
    outfit = lines.index(f'\t\t"{original}" "{old_count}"')
    slots = [f'\t\t"{gun}" 1']
    if old_count > 1:
        slots.extend([f'\t\t"{original}" {old_count-1}', '\t\t"BSG Medium Shield Warhead" 12'])
    lines[outfit:outfit+1] = slots
    return f'ship "{hull}"\n' + '\n'.join(lines) + '\n\n'


def fixture(hull, gun, repo=REPO):
    launched = ''
    action = 'primary'
    if 'Battery (Shield)' in gun:
        action = 'secondary'
        if hull == 'Arsenal Thunderbolt':
            loaded = '"outfit (flagship installed): BSG Medium Shield Warhead" < 12'
        else:
            loaded = ('"outfit (flagship installed): BSG XL Shield Warhead" + '
                      '"outfit (flagship installed): BSG XL Hull Warhead" < 24')
        launched = f'\t\tassert\n\t\t\t{loaded}\n'
    select = controls('select', 1) if action == 'secondary' else ''
    return test_loadout(repo, hull, gun) + INTEGRATION['PORT'] + INTEGRATION['starting']([hull]) + f"""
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
{controls('', 2)}{select}\t\tdebug "ARSENAL_GIRO"
{controls('left', 3)}\t\tdebug "ARSENAL_FUEGO_IZQUIERDA"
{controls(action, 3)}\t\tdebug "ARSENAL_GIRO_DERECHA"
{controls('right', 3)}\t\tdebug "ARSENAL_FUEGO_DERECHA"
{controls(action, 3)}{launched}\t\tdebug "ARSENAL_VUELO_OK {hull}"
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
    (test/'arsenal.txt').write_text(fixture(*HULLS[args.caso], args.repo))
    preferences = (args.codigo_motor/'tests/integration/config/preferences.txt').read_text()
    zoom = 4 if args.caso == 'saturation' else 6
    (cfg/'preferences.txt').write_text(preferences + f'\n"window size" 960 672\n"view zoom" {zoom}\n')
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
