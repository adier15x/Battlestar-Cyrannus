"""Reexporta los montajes sin tocar datos, tienda ni proyectiles."""
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from preparar import REPO, MODELOS, fotogramas, render

manifest = REPO / 'docs/arsenal_propio/recursos.json'
jobs = json.loads(manifest.read_text())
mounts = {r:j for r,j in jobs.items() if j['method']=='mount'}
if set(MODELOS) != {j['chassis'] for j in mounts.values()}:
    raise ValueError('El catálogo de montajes ha cambiado. Revisar los perfiles de vuelo.')
for route, job in mounts.items():
    job['output'] = fotogramas(job['chassis'])
    render(route, job, REPO)
manifest.write_text(json.dumps(jobs, ensure_ascii=False, indent=2)+'\n')
print(f'{len(mounts)} montajes en dos resoluciones.')
