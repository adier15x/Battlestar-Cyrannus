"""Reexporta solo la serie indicada desde sus fuentes. Ejecutar desde la raíz del plugin."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from preparar import REPO, render
from torretas.cenital import PILOTOS, SEGUNDA, TERCERA, CUARTA, QUINTA, SEXTA, SEPTIMA

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument('--segunda', dest='modelos', action='store_const', const=SEGUNDA)
    grupo.add_argument('--tercera', dest='modelos', action='store_const', const=TERCERA)
    grupo.add_argument('--cuarta', dest='modelos', action='store_const', const=CUARTA)
    grupo.add_argument('--quinta', dest='modelos', action='store_const', const=QUINTA)
    grupo.add_argument('--sexta', dest='modelos', action='store_const', const=SEXTA)
    grupo.add_argument('--septima', dest='modelos', action='store_const', const=SEPTIMA)
    modelos = parser.parse_args().modelos or PILOTOS
    jobs = json.loads((HERE.parent/'recursos.json').read_text())
    for route, job in jobs.items():
        if job['method'] in ('store', 'mount') and job['chassis'] in modelos:
            render(route, job, REPO)
            print(route)
