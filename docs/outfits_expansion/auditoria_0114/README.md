# Auditoría de equipamiento de Cyrannus ES en Endless Sky 0.11.4

Auditoría de la [PR #20](https://github.com/adier15x/Battlestar-Cyrannus/pull/20), sobre el `main` español `14d7de2f073c90f395b2dd64798c5a63f246c03c`. El [manifiesto](manifest.json) fija la AppImage, su ejecutable extraído, las fuentes, las revisiones y las semillas. [Resultados](RESULTADOS.md) · [Matriz](matriz-casos.csv) · [Balance individual](balance-antes-despues.csv) · [Evidencia](evidencia/)

## Reproducción

Requiere Linux x86-64, Python 3.10 o posterior, la AppImage oficial extraída y el tag **v0.11.4**. El banco aparte requiere CMake ≥3.25, un compilador C++20 y las dependencias descritas por Endless Sky. Desde el checkout de la auditoría:

```bash
APP=/ruta/squashfs-root
ES_SOURCE=/ruta/endless-sky-v0.11.4
CHECK=$(mktemp -d)
git worktree add --detach "$CHECK/base" 14d7de2f073c90f395b2dd64798c5a63f246c03c
git worktree add --detach "$CHECK/historica" 98f9e7a79ac792e37971dc1d9b940e122b3e700b
git worktree add --detach "$CHECK/pr20" 02a13d5619b0d6b4d3d56b9ac43c66dc0c4bdc43
export LD_LIBRARY_PATH="$APP/usr/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export PYTHONDONTWRITEBYTECODE=1
AUDIT=docs/outfits_expansion/auditoria_0114
SUITE=docs/outfits_expansion/mediciones

git -C "$ES_SOURCE" rev-parse HEAD
git -C "$ES_SOURCE" describe --exact-match --tags
sha256sum "$APP/usr/bin/endless-sky"

python3 "$AUDIT/comprobar_descripcion.py" "$CHECK/base"
python3 "$AUDIT/comprobar_descripcion.py" .
python3 docs/outfits_expansion/validar.py --base "$CHECK/historica" --repo "$CHECK/pr20" \
  --engine "$APP/AppRun" --resources "$APP" --out "$CHECK/catalogo-pr20"
python3 docs/outfits_expansion/validar.py --base "$CHECK/historica" --base-actual "$CHECK/base" \
  --repo . --engine "$APP/AppRun" --resources "$APP" --out "$CHECK/catalogo-candidato"

python3 "$AUDIT/ejecutar.py" --repo "$CHECK/base" --historical "$CHECK/historica" \
  --engine "$APP/AppRun" --source "$ES_SOURCE" --resources "$APP" --out "$CHECK/base-integrada" \
  --case argos-colonial --case argos-antiguo-colonial --case tienda-08
python3 "$AUDIT/ejecutar.py" --historical "$CHECK/historica" \
  --engine "$APP/AppRun" --source "$ES_SOURCE" --resources "$APP" --out "$CHECK/candidata-integrada" \
  --case argos-cylon --case argos-antiguo-cylon --case argos-captura --case ftl-ascua
python3 "$AUDIT/combate.py" --repo "$CHECK/base" --engine "$APP/AppRun" \
  --resources "$APP" --source "$ES_SOURCE" --out "$CHECK/duelos"

cmake -S "$SUITE" -B "$CHECK/build" -DES_SOURCE="$ES_SOURCE" -DCMAKE_BUILD_TYPE=Release
cmake --build "$CHECK/build" --target ensayos_motor -j 4
mkdir -p "$CHECK/banco/plugins" "$CHECK/banco-base/plugins" "$CHECK/banco-historico/plugins"
ln -s "$PWD" "$CHECK/banco/plugins/Battlestar-Cyrannus"
ln -s "$CHECK/base" "$CHECK/banco-base/plugins/Battlestar-Cyrannus"
ln -s "$CHECK/historica" "$CHECK/banco-historico/plugins/Battlestar-Cyrannus"
for branch in banco banco-base banco-historico; do
  if [ "$branch" = banco-historico ]; then set -- --historical; else set --; fi
  SDL_VIDEODRIVER=offscreen ALSOFT_DRIVERS=null XDG_CACHE_HOME="$CHECK/$branch/cache" \
    "$CHECK/build/ensayos_motor" -r "$APP" -c "$CHECK/$branch" "$@" \
    > "$CHECK/$branch.csv" 2> "$CHECK/$branch.log"
done
```

Para probar únicamente el presupuesto legal de instalación, añade `--compatibilidad` al banco de la base actual o del candidato. Cada fila registra cuántas unidades permite `Outfit::CanAdd` a partir del casco y del equipo indicado.

El chequeo de Nexo devuelve 1 en la base y 0 en el candidato. Los ejecutores de 0.11.4 emiten un marcador después de las aserciones. Un timeout queda registrado como `BLOCKED`. `ejecutar.py --help` muestra el filtro de casos. `tienda-01` a `tienda-30` verifican compras individuales en talleres de producción, con la reputación y los permisos declarados en el fixture. Los lotes `lote-01`, `lote-06`, etc., reutilizan el proceso con pilotos separados. Los argumentos `--case` se pueden repetir. Los alias `AR-06`, `AS-04`, `RG-04` y `RG-05` seleccionan los flujos correspondientes. `RG-03` requiere `--historical`. Se usa un proceso por defecto para evitar repetir las terminaciones de memoria observadas al abrir varios talleres.

Los casos Argos preparan el casco de producción y los outfits de fábrica, salvo el módulo retirado cuando se indica. El banco de dos cazas se instala y se guarda mediante el juego. Cada recarga abre un proceso nuevo. Para la captura se prepara una Basestar de producción y se usan las teclas del diálogo de abordaje. Las tiendas aisladas de Argos tienen un solo artículo y las mismas licencias de producción. El FTL usa dos sistemas sintéticos enlazados y el motor de salto montado de fábrica. [Fixtures generados por el ejecutor](ejecutar.py) · [Flujos](flujos.py)

El banco enlazado puede fijar daño y acceso a recursos para medir diferencias. El duelo usa IA, disparos y colisiones en el ejecutable oficial. Sus resultados se limitan a la primera incapacitación. `combate.py --encounter colonial --seed 42` y `--encounter cylon --seed 42` conservan la composición y cambian el lado del módulo experimental. La prueba anterior `CE carrier` cubre lanzamiento y recuperación con equipo de fábrica. Los perfiles y logs extensos se regeneran con los comandos y permanecen fuera de `data/`.

Para las regresiones anteriores, usa [PRUEBAS.md](../PRUEBAS.md#reproducir), [mediciones/README.md](../mediciones/README.md#reproducción) y las [pruebas de EW02](../../electronic_warfare/02_implementacion/README.md). Se conservan las mediciones históricas de la PR #20. La opción `--base-actual` permite comprobar la revisión vigente y registra los talleres condicionales adicionales sin relajar la igualdad del resto de archivos de producción frente al baseline.
