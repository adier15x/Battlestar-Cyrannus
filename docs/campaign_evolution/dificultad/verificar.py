"""Valida los controles y resume los ensayos sin confundirlos con victorias de misión."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
import sys

OUT = Path(sys.argv[1])
RESULTS = ["ventaja", "insignia", "perdida", "blanco destruido", "limite"]


def rows(name):
    with (OUT / name).open(encoding="utf8") as f:
        yield from csv.reader(f, delimiter="\t")


def require(test, detail):
    if not test:
        raise ValueError(detail)


def check(name):
    for i, (given, result) in enumerate(zip(rows(name + ".in"), rows(name + ".log"), strict=True)):
        require([given[0][1:], *given[1:3]] == result[:3], (name, i, result))
        if name == "sensores":
            # Acepta el genérico, la alternativa y el DRADIS integrado.
            # Rechaza el tipo equivocado, la pieza en la bodega y la ausencia de sensor.
            expected = str(int(i % 6 < 3))
            require(result[4] == result[7] == expected and result[5] == "1", result)
        else:
            require(result[3:] == ["1"] * 5, result)
    print(name, i + 1)


for group in ("Colonial", "Cylon", "sensores"):
    check(group)

cases = list(rows("escenarios.tsv"))
actual = {}
for mission, hull, seed, result, steps in rows("resultados.tsv"):
    key = (mission, hull, seed)
    require(key not in actual and result in RESULTS and 0 < int(steps) <= 5400, key)
    actual[key] = result
summary = defaultdict(Counter)
for mission, hull, seed, *_ in cases:
    summary[mission, hull][actual.pop((mission, hull, seed))] += 1
require(not actual, "Resultados sobrantes")
with (OUT / "resumen.tsv").open("w", encoding="utf8") as f:
    table = csv.writer(f, delimiter="\t", lineterminator="\n")
    table.writerow(["ruta", "paso", "id", "variante", "nave", "serie", *RESULTS])
    route = rows("ruta.tsv")
    next(route)
    for side, i, mission, _, _, _, _, ship, total in route:
        prefix = [side, i, mission]
        if not int(total):
            table.writerow([*prefix, "-", ship, "solo escala", *(["-"] * len(RESULTS))])
        for n in range(1, int(total) + 1):
            models = [h for m, h in summary if m == f"{mission}#{n}"]
            require(len(models) == (3 if mission.endswith("Development 07") else 2) and ship in models, (mission, n))
            for hull in models:
                count = summary.pop((f"{mission}#{n}", hull))
                table.writerow([*prefix, n, hull, "etapa" if hull == ship else "comparación",
                                *(count[k] for k in RESULTS)])
require(not summary, "Formaciones ajenas al recorrido")
print(len(cases), "combates")
