"""Reexporta solo las tres torretas desde sus fuentes. Ejecutar desde la raíz del plugin."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from preparar import REPO, render
from torretas.cenital import PILOTOS

if __name__ == '__main__':
    jobs = json.loads((HERE.parent/'recursos.json').read_text())
    for route, job in jobs.items():
        if job['method'] in ('store', 'mount') and job['chassis'] in PILOTOS:
            render(route, job, REPO)
            print(route)
