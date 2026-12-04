#!/usr/bin/env python3
"""Verifica cobertura, consistencia y alcance documental frente al commit base."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess

from auditar import csv_read, files, ship_id

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('repo',type=Path)
parser.add_argument('salida',type=Path)
parser.add_argument('native',type=Path)
parser.add_argument('--base',default='86a45ab1634f7ad80a9fe175be69287be6573bda')
args=parser.parse_args()
read=lambda name:csv_read(args.salida/(name+'.csv'))
inv=read('inventario_naval')
effective=read('configuraciones_efectivas')
summary=json.loads((args.salida/'resumen.json').read_text())
root_defs=[n for n in files(args.repo,True) if n.t[0]=='ship' and len(n.t)>=2]
root_counts=Counter(ship_id(n.t) for n in root_defs)
stock={r['id']:r for r in inv if r['tipo']!='NPC/instancia en línea'}
inline=[r for r in inv if r['tipo']=='NPC/instancia en línea']
assert set(root_counts)==set(stock)
for id_,count in root_counts.items():
    assert int(stock[id_]['cantidad_definiciones'])==count,(id_,count)
assert len(inv)==len({r['id'] for r in inv})==len(effective)
assert {r['id'] for r in inv}=={r['id'] for r in effective}
assert len(root_defs)==summary['definiciones_raiz']
assert len(stock)==summary['id_stock']==summary['pares_nativos_verificados']
assert len(inline)==summary['en_linea']
for row in effective:
    if row['id'] in stock:
        assert row['estado']=='Verificada',row['id']
        assert not json.loads(row['divergencias']),row['id']
    if row['nave_base']:
        assert json.loads(row['herencia']),row['id']
links=[(row['nave'],row['outfit'],int(row['instaladas'])) for row in read('equipamientos_redundantes')]
assert sorted(links)==sorted((row['id'],key,val) for row in effective for key,val in json.loads(row['equipo']).items())
assert len(read('contradicciones_navales'))==summary['contradicciones']
cmp=read('comparacion_variantes')
assert sum(r['estado']=='Comparado' for r in cmp)==summary['variantes_evaluadas']
assert len([r for r in cmp if r['tipo']=='Variante explícita' and r['estado']=='Comparado'])==summary['con_base']
assert all(r['origen']!='Revisar manualmente' for r in read('referencias_recursos'))
changed=subprocess.check_output(['git','-C',str(args.repo),'diff','--name-only',args.base],text=True).splitlines()
assert all(path.startswith('docs/electronic_warfare/01_auditoria/') for path in changed),changed
untracked=subprocess.check_output(['git','-C',str(args.repo),'ls-files','--others','--exclude-standard'],text=True).splitlines()
assert all(path.startswith('docs/electronic_warfare/01_auditoria/') for path in untracked),untracked
asset_log=next((args.native/p for p in ('native-validation.log','validation.log') if (args.native/p).exists()))
assert 'Parse completed with no error(s).' in asset_log.read_text()
print(f'OK: {len(root_defs)} bloques, {len(stock)} IDs de stock, {len(inline)} instancia(s), {len(links)} pares nave/outfit.')
