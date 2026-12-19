"""Comprueba la recogida de mineral con el ejecutable oficial y un escenario temporal."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
from tempfile import mkdtemp

from semantica import documents

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from probar_vuelo import INTEGRATION, controls


def scenario(repo, faction):
    miner = 'BC col Mining Laser Turret'
    hull = {'colonial': 'BSG Colonial Ore Miner', 'cylon': 'BSG Prospecting Skiff'}[faction]
    for relative, nodes in documents(repo).items():
        for node in nodes:
            if node.tokens != ('ship', hull):
                continue
            lines = (repo/relative).read_text().splitlines(keepends=True)
            first = int(node.site.rsplit(':', 1)[1])
            tail = next((i for i in range(first, len(lines)) if lines[i].strip()
                         and not lines[i][0].isspace()), len(lines))
            source = ''.join(lines[first:tail])
            break
        else:
            continue
        break
    else:
        raise RuntimeError(hull)
    if faction == 'cylon':
        source = source.replace(miner, 'BC cyl Mining Laser Turret')
        miner = 'BC cyl Mining Laser Turret'
    # Despegue dentro de un cinturón compacto. La mena y el daño son los originales.
    port = INTEGRATION['PORT'].replace('habitable 1000', 'habitable 1000\n\tbelt 55\n\tminables silicon 8 0')
    port = port.replace('sprite "planet/earth"', 'sprite "planet/rock17"').replace('distance 800', 'distance 10')
    launched = ('		debug "MINERIA_PUERTO"\n		input\n			key d\n'
                + controls('', 25) + '		assert\n			"flagship landed" == 0\n')
    target = controls('"nearest asteroid"', 1)
    warmup = controls('stop', 80)
    mining = controls('primary', 620)
    return port + f'ship "Arsenal Miner {faction}"\n' + source + '\n' + INTEGRATION['starting']([f'Arsenal Miner {faction}']) + f'''
test "Arsenal mineral oficial"
	status active
	sequence
{INTEGRATION['START_AND_DEPART']}{launched}		assert
			"outfit (flagship installed): {miner}" == 1
			"outfit (flagship cargo): Silicon" == 0
		debug "MINERIA_EN_VUELO"
{warmup}{target}{mining}		debug "MINERIA_TRAMO_DE_DISPARO"
		assert
			"outfit (flagship cargo): Silicon" > 0
		debug "ARSENAL_MINERIA_OFICIAL_OK"
'''


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('repo', type=Path)
    p.add_argument('juego', type=Path)
    p.add_argument('codigo', type=Path)
    p.add_argument('salida', type=Path)
    p.add_argument('faccion', choices=('colonial', 'cylon'))
    a = p.parse_args()
    a.salida.mkdir(parents=True, exist_ok=True)
    profile = Path(mkdtemp(prefix=a.faccion+'-',dir=a.salida))
    plugins = profile/'plugins'
    fixture = plugins/'ZZArsenalAuditoria'/'data'
    fixture.mkdir(parents=True)
    (plugins/'Battlestar-Cyrannus').symlink_to(a.repo.resolve(), target_is_directory=True)
    (fixture/'oficial.txt').write_text(scenario(a.repo, a.faccion))
    prefs = (a.codigo/'tests/integration/config/preferences.txt').read_text()
    (profile/'preferences.txt').write_text(prefs+'\n"window size" 480 360\n')
    env = dict(os.environ, SDL_VIDEODRIVER='offscreen', ALSOFT_DRIVERS='null', LIBGL_ALWAYS_SOFTWARE='1',
               LP_NUM_THREADS='2', XDG_CACHE_HOME=str(profile/'cache'))
    with (profile/'motor.log').open('w') as log:
        try:
            result = subprocess.run([a.juego/'AppRun','-r',a.juego,'-c',profile,'--rng-seed','42',
                '--tq-threads','2','--test','Arsenal mineral oficial','--debug'], env=env,
                stdout=log, stderr=subprocess.STDOUT, timeout=115)
            code = result.returncode
        except subprocess.TimeoutExpired:
            code = 124
    print(profile)
    print('Retorno:', code)
    return code if code else int('ARSENAL_MINERIA_OFICIAL_OK' not in (profile/'motor.log').read_text())


if __name__ == '__main__':
    raise SystemExit(main())
