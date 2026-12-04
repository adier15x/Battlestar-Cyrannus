# Reproducción de EW01

Requisitos. Python 3.10 o posterior, Git y los recursos y ejecutable oficial de Endless Sky 0.11.4. El código fuente consultado corresponde a la etiqueta `v0.11.4`. El directorio recursos contiene `data/`, `images/` y `sounds/`. La ejecución abre una configuración temporal con un solo complemento y no actualiza partidas reales.

Desde el directorio `01_auditoria`, apunta `REPO_EW` a una copia en el commit auditado `86a45ab1634f7ad80a9fe175be69287be6573bda`. Para reproducir lo publicado, usa la rama de documentación y comprueba que no difiere de ese commit fuera de `docs/electronic_warfare/01_auditoria/`. Define también `ES_ROOT_EW` y `ES_EXE_EW`.

```sh
export PYTHONDONTWRITEBYTECODE=1
mkdir -p /tmp/ew01-repro
python3 herramientas/auditar.py "$REPO_EW" \
  --resources "$ES_ROOT_EW" --engine "$ES_EXE_EW" \
  --native-dir /tmp/ew01-repro/native --out /tmp/ew01-repro
python3 herramientas/recursos.py "$REPO_EW" "$ES_ROOT_EW" /tmp/ew01-repro
python3 herramientas/catalogo_computadoras.py
python3 herramientas/validar.py "$REPO_EW" /tmp/ew01-repro /tmp/ew01-repro/native
```

En la AppImage extraída, establece `LD_LIBRARY_PATH` para incluir `$ES_ROOT_EW/usr/lib` y usa `$ES_ROOT_EW/AppRun` como ejecutable. Sin `--engine`, el análisis consume los tres CSV de referencia `native-ships.csv`, `native-yards.csv` y `native-outfits.csv` ya producidos. El motor se usa como oráculo independiente de métricas, ofertas iniciales y referencia de outfits. La configuración efectiva se reconstruye con el parser Python de estos datos y se coteja con el oráculo. Un modelo que difiere figura como `Reconciliar`. El CSV conserva los atributos numéricos, equipos, puntos de montaje declarados y grupos heredados. Los efectos visuales, animaciones, la asignación final de un arma a una montura concreta y las decisiones de IA pertenecen al motor.

La planilla `naves_historicas.csv` es la entrada curada para repetir el cruce de familias. `computadoras.tsv` conserva el inventario histórico curado. Los catálogos no necesitan acceso a Fandom para volver a generarse. Las fichas ausentes están registradas con sus campos sin confirmar.

## Boss Loot

Fija el repositorio externo en `bf5885148d3c6db951b0d8eeaffa6d6978a9c764`. Prepara un directorio de trabajo con `revision.txt` (el SHA indicado), los `.txt` de `myplugins/boss.loot/data/` copiados en `data/` y `arbol.tsv` con ruta completa, SHA de blob y tamaño, separados por tabuladores. El script verifica las coincidencias con el índice Git local. El catálogo de imágenes usa el árbol remoto y no requiere descargar imágenes.

```sh
export BOSS_REF_EW=bf5885148d3c6db951b0d8eeaffa6d6978a9c764
gh api "repos/zuckung/endless-sky-plugins/git/trees/$BOSS_REF_EW?recursive=1" \
  --jq '.tree[] | select(.path|startswith("myplugins/boss.loot/")) | select(.type=="blob") | [.path,.sha,(.size|tostring)] | @tsv' \
  > "$BOSS_INPUT_EW/arbol.tsv"
python3 herramientas/boss_loot.py "$BOSS_INPUT_EW" "$REPO_EW" /tmp/ew01-repro
```

## Prueba de capacidad informática

`prueba_capacidad.txt` es un fixture de auditoría. Instálalo en el `data/` de un plugin de **una configuración temporal sin Cyrannus**, y copia las preferencias de pruebas de integración del motor para desactivar los mensajes iniciales de ayuda. Se necesita renderizado porque la selección en el vendedor depende de los elementos dibujados. La prueba simula la compra de un primer módulo y el intento de comprar un segundo con la capacidad agotada. Comprueba también que la primera compra cambia la potencia de escaneo.

```sh
CONF_EW="$(mktemp -d)"
mkdir -p "$CONF_EW/plugins/ew01-prueba/data"
cp herramientas/prueba_capacidad.txt "$CONF_EW/plugins/ew01-prueba/data/"
cp "$ES_SOURCE_EW/tests/integration/config/preferences.txt" "$CONF_EW/"
XDG_CACHE_HOME="$CONF_EW/cache" ALSOFT_DRIVERS=null SDL_VIDEODRIVER=offscreen LIBGL_ALWAYS_SOFTWARE=1 \
  "$ES_EXE_EW" -r "$ES_ROOT_EW" -c "$CONF_EW" -d --test "EW01 Custom Outfit Capacity"
```
