#!/usr/bin/env python3
"""Exporta el catálogo de fuentes curadas, sin extrapolar cifras."""
from pathlib import Path

from auditar import csv_write

root = Path(__file__).resolve().parent
historical = 'https://www.scribd.com/document/451276702/Ships-Skills-Items-prices-and-more-finado-BSGO'
community = 'https://bsgo.fandom.com/wiki/Category:Equipment'
nova = 'https://www.playbsgo.com/guides/upgrade-costs.html'
fields = ['nombre_documentado','faccion','categoria_funcional','tamano','funcion','adaptacion_es','clase_es','evidencia']
rows = []
for line in (root/'computadoras.tsv').read_text().splitlines():
    row=dict(zip(fields,line.split('\t'),strict=True))
    evidence=row['evidencia']
    row['origen']='Nova, continuidad sin confirmar' if evidence.startswith('Nova,') else 'Lista comunitaria histórica'
    row['fuente']=' | '.join(url for needle,url in (('EaCy',historical),('original',community),('Nova',nova)) if needle in evidence)
    row.update(energia='No confirmada',graficos_originales='No verificados',estadisticas='Sin transcripción de cifras ambiguas',
               restricciones='Slot informático y talla si están documentados. Exclusividad de modelo sin confirmar salvo nota.',
               propuesta_nombre='')
    rows.append(row)
csv_write(root.parent,'catalogo_computadoras_bsgo.csv',rows)
