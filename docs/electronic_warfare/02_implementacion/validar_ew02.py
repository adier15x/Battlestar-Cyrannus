#!/usr/bin/env python3
"""Verifica EW02 y compara dos ejecuciones de las herramientas de EW01."""
import argparse
import csv
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '01_auditoria/herramientas'))
from auditar import csv_read, csv_write, files


def validate(repo, before, after, output):
    new_data = list(files(repo, True))
    by_file = [n for n in new_data if n.site.startswith('data/electronic_warfare02.txt:')]
    modules = {n.t[1]: n for n in by_file if n.t[0] == 'outfit'}
    assert len(modules) == 16
    states = {c.t[0] for n in modules.values() for w in n.children if w.t[0] == 'weapon' for c in w.children}
    assert states >= {'ion damage','scrambling damage','disruption damage','slowing damage','discharge damage'}
    images = set()
    for name, node in modules.items():
        values = {c.t[0]: c.t[1] for c in node.children if len(c.t) >= 2}
        assert float(values['outfit space']) < 0 and float(values['mass']) > 0 and float(values['cost']) > 0
        assert float(values['bsg computer capacity']) in (-1, -2)
        assert sum(k.startswith('bsg ew ') and float(v) == -1 for k,v in values.items()) == 1, name
        image = values['thumbnail']
        assert image not in images, image
        images.add(image)
        if image.startswith('outfit/cyrannus_ew/'):
            assert all((repo/f'images/{image}{suffix}.png').is_file() for suffix in ('','@2x'))
    for side, planet in [('Colonial','Picon Orbital Yards'), ('Cylon','Bastion Service Array')]:
        stock = f'BSG {side} Electronic Systems'
        catalogue = next(n for n in by_file if n.t == ['outfitter',stock])
        assert {c.t[0] for c in catalogue.children} == {n for n in modules if n.startswith(f'BSG {side} ')}
        assert any(n.t==['planet',planet] and any(c.t==['add','outfitter',stock] for c in n.children) for n in new_data)
    vanilla = {r['id']:r for r in csv_read(before/'configuraciones_efectivas.csv')}
    updated = {r['id']:r for r in csv_read(after/'configuraciones_efectivas.csv')}
    assert vanilla.keys() == updated.keys()
    metrics=('cost','mass','speed','accel','turn','energy generation','max energy usage','energy capacity',
             'max heat generation','max heat dissipation','outfit space','weapon capacity','engine capacity',
             'outfit scan power','cargo scan power','tactical scan power','asteroid scan power')
    changed = []
    for name, row in updated.items():
        old = vanilla[name]
        attrs = json.loads(row['atributos_efectivos'])
        chassis = json.loads(row['atributos_casco'])
        old_chassis = json.loads(old['atributos_casco'])
        old_equipment = json.loads(old['equipo'])
        equipment = json.loads(row['equipo'])
        assert {k:v for k,v in chassis.items() if not k.startswith(('bsg computer','bsg ew '))} == old_chassis,name
        assert {k:v for k,v in equipment.items() if k not in modules} == old_equipment,name
        assert row['estado'] in ('Verificada','En línea, sin exportación nativa'),(name,row['divergencias'])
        if not chassis.get('bsg computer capacity'):
            continue
        assert all(v >= 0 for k,v in attrs.items() if k.startswith(('bsg computer','bsg ew '))), name
        assert all(float(row[k]) >= min(0, float(old[k])) -.0001 for k in ('outfit space','weapon capacity','engine capacity')), name
        assert float(row['max energy usage']) - float(row['energy generation']) <= max(0.0,float(old['max energy usage'])-float(old['energy generation'])) + .0001, name
        assert float(row['max heat generation'])-float(row['max heat dissipation']) <= max(0.0,float(old['max heat generation'])-float(old['max heat dissipation'])) + .0001, name
        for field in ('shields','hull','required crew','bunks','gun ports','turret mounts'):
            assert row[field] == old[field], (name,field)
        diff=dict(id=name,base=row['nave_base'],capacidad_instalada=chassis['bsg computer capacity'],
                  capacidad_disponible=attrs['bsg computer capacity'],
                  modulos_fabrica=' | '.join(sorted(equipment.keys() & modules.keys())),estado=row['estado'])
        old_attrs = json.loads(old['atributos_efectivos'])
        for key in ('turn multiplier', 'acceleration multiplier', 'active cooling', 'radar jamming',
                    'ion protection', 'ion resistance', 'bsg ew sensor channel', 'bsg ew defense channel',
                    'bsg ew control channel', 'bsg ew power channel', 'bsg ew emitter channel'):
            diff[f'{key} antes'] = old_attrs.get(key, 0)
            diff[f'{key} despues'] = attrs.get(key, 0)
        for key in metrics:
            diff[f'{key} antes']=old[key]
            diff[f'{key} despues']=row[key]
        changed.append(diff)
    assert all(0 < r['capacidad_instalada'] <= 5 for r in changed)
    assert all(float(updated[r]['cost']) <= 3_100_000 for r in
                ('Colonial Viper','Cylon Raider','Colonial Raptor (Artillery)','Cylon Heavy Raider (Artillery)'))
    csv_write(output.parent,output.name,changed)
    print(f'{len(modules)} módulos, {len(changed)} cascos con capacidad, {sum(bool(r["modulos_fabrica"]) for r in changed)} configuraciones con módulo de fábrica.')
    print(f'{len(updated)} configuraciones verificadas o identificadas en línea, sin cambios de casco fuera de las claves EW.')
    return changed


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for arg in ('repo','before','after','output'):
        cli.add_argument(arg,type=Path)
    args=cli.parse_args()
    validate(args.repo.resolve(),args.before,args.after,args.output)
