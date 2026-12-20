"""Reexporta solo la serie indicada desde sus fuentes. Ejecutar desde la raíz del plugin."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from preparar import REPO, render
from torretas.cenital import PILOTOS, SEGUNDA

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--segunda', action='store_true', help='Exportar los cinco chasis siguientes')
    modelos = SEGUNDA if parser.parse_args().segunda else PILOTOS
    jobs = json.loads((HERE.parent/'recursos.json').read_text())
    for route, job in jobs.items():
        if job['method'] in ('store', 'mount') and job['chassis'] in modelos:
            render(route, job, REPO)
            print(route)
