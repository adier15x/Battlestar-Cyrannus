"""Exporta los logs crudos a tablas sin confundir metadatos de arte con física."""
import argparse
import csv
from pathlib import Path
import re

MINING = ('semilla','nave','arma','remos','veta','mineral','salud_inicial','ticks_extraccion','primer_impacto',
          'disparos','impactos','dano_aplicado','bultos_generados','unidades_generadas','unidades_recogidas',
          'restantes','carga_antes','carga_despues','energia_inicial','energia_minima','calor_inicial','calor_maximo',
          'energia_de_disparo','calor_de_disparo','ticks_recogida','recogido_lleno','traccion_fuera',
          'traccion_dentro','traccion_reenganche')
COMBAT = ('caso','nave','equipo','rumbo','giro_del_puerto','disparos','colisiones','primer_disparo',
          'primer_impacto','dano_escudo','dano_casco','id_municion','municion_antes','municion_despues',
          'id_contrario','contrario_antes','contrario_despues','disparos_vacio','disparos_reabastecido',
          'energia_inicial','energia_minima','calor_maximo')
STORE = ('equipo','planeta','nave','precio_nominal','coste','reembolso','num_licencias','instalado_final')


def write(path, keys, rows):
    with path.open('w', newline='') as file:
        out = csv.writer(file, lineterminator='\n')
        out.writerow(keys)
        for row in rows:
            if len(row) != len(keys):
                raise ValueError((path, row))
            out.writerow(row)


def read_logs(base, filename, tag):
    for series, (label, identity) in enumerate(STATES.items()):
        p = base/label/filename
        if p.exists():
            for row in csv.reader(p.read_text().splitlines()):
                if row and row[0] == tag:
                    yield (label, identity, *row[1:])


def old_cases(root, output):
    visual, numeric, tractors = [], [], []
    for label, identity in STATES.items():
        filename = root/label/'ensayos-22.log'
        for line in filename.read_text().splitlines():
            if line.startswith('ARMA '):
                gear, hull, art, resolution = line[5:].split(' / ')
                visual.append((label, identity, gear, hull, art, *resolution.split('x')))
            elif re.match(r'\s*\d+ grados', line):
                numbers = [value.strip().partition(' ')[0] for value in line.split(' / ')]
                numeric.append((label, identity, gear, hull, *numbers))
            elif re.match(r'\s*tractor \d+ grados', line):
                angle, effects = re.findall(r'\d+', line)
                tractors.append((label, identity, gear, hull, angle, effects))
    write(output/'ensayos-22-arte.csv', ('estado','revision','equipo','nave','sprite','ancho','alto'), visual)
    write(output/'ensayos-22-fisica.csv', ('estado','revision','equipo','nave','rumbo','disparos','consumidos',
                                          'escudo','casco','mineral'), numeric)
    write(output/'ensayos-22-tractor.csv', ('estado','revision','equipo','nave','rumbo','efectos'), tractors)


STATES = {'base': 'd80e31a9d809d1f9a4b54476cd6abd5cc9d78cef',
          'revisado': 'd67592bdf39f2d5ef2272cc63f0ca715ffb95d78',
          'candidata': '044e2565d3be5a908214b5510402c15bb06b5253'}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('logs', type=Path)
    p.add_argument('salida', type=Path)
    a = p.parse_args()
    a.salida.mkdir(parents=True, exist_ok=True)
    for filename, tag, log, header in (
            ('mineria', 'MINA', 'mineria.log', MINING),
            ('combate', 'COMBATE', 'combate-final.log', COMBAT),
            ('combate-remos', 'COMBATE_TRACTOR', 'combate-final.log', ('caso','rumbo','ticks_recogida')),
            ('tienda', 'TIENDA', 'tienda-final.log', STORE)):
        write(a.salida/f'{filename}.csv', ('estado','revision',*header), read_logs(a.logs, log, tag))
    old_cases(a.logs, a.salida)
