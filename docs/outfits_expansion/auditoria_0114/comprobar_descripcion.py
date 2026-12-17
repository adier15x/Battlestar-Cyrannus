#!/usr/bin/env python3
"""Comprueba que el texto de Nexo describe la fuente de calor en 0.11.4."""
import argparse
import csv
from pathlib import Path
import re

NEXO = "BSG Cylon Bus superconductor Nexo"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    args = parser.parse_args()
    data = (args.repo / "data/zzzz_equipamiento_especializado.txt").read_text(encoding="utf-8")
    block = re.search(rf'^outfit "{NEXO}"\n(?:\t.*\n)+', data, re.M)
    if not block:
        parser.error("No se encuentra Nexo")
    heat = re.search(r'^\t"heat generation" ([0-9.]+)$', block[0], re.M)
    description = re.search(r'^\tdescription "(.*)"$', block[0], re.M)[1]
    with (args.repo / "docs/outfits_expansion/catalogo.csv").open(encoding="utf-8", newline="") as handle:
        catalog = next(record for record in csv.DictReader(handle) if record["id"] == NEXO)
    print(f"heat generation: {heat[1] if heat else 'ausente'}")
    print(f"Descripción del equipo: {description}")
    print(f"Descripción del catálogo: {catalog['descripcion']}")
    if not heat or float(heat[1]) <= 0 or "genera calor" not in description or catalog["descripcion"] != description:
        print("FAIL Nexo")
        return 1
    print("PASS Nexo")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
