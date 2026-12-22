# Instalar y reproducir EW02

EW02 ya forma parte del complemento. Instala el paquete completo en una carpeta limpia siguiendo el [README](../../../README.md). El parche incremental para `eeb27d3` quedó integrado en [43dbcd1](https://github.com/adier15x/Battlestar-Cyrannus/commit/43dbcd1). La copia de partidas que se describe abajo funciona desde el repositorio de desarrollo sin ese parche.

## Ejecutar la comparación

Se requieren Python 3.10 o posterior y Endless Sky 0.11.4. Ejecuta desde la raíz del repositorio y define `ES_RESOURCES` y `ES_BINARY` con rutas absolutas. Para AppImage extraída, `ES_BINARY` es `AppRun` y `LD_LIBRARY_PATH` incluye el directorio `usr/lib` extraído.

```sh
export PYTHONDONTWRITEBYTECODE=1
EW_WORK="$(mktemp -d)"
git worktree add --detach "$EW_WORK/base" eeb27d3
EW01=docs/electronic_warfare/01_auditoria/herramientas
EW02=docs/electronic_warfare/02_implementacion
python3 "$EW01/auditar.py" "$EW_WORK/base" --resources "$ES_RESOURCES" --engine "$ES_BINARY" \
  --native-dir "$EW_WORK/antes/native" --out "$EW_WORK/antes"
python3 "$EW01/auditar.py" . --resources "$ES_RESOURCES" --engine "$ES_BINARY" \
  --native-dir "$EW_WORK/despues/native" --out "$EW_WORK/despues"
python3 "$EW02/validar_ew02.py" . "$EW_WORK/antes" "$EW_WORK/despues" "$EW_WORK/comparacion.csv"
python3 "$EW01/recursos.py" . "$ES_RESOURCES" "$EW_WORK/despues"
```

## Copiar una partida anterior

Cierra el juego. Indica la partida original y una ruta nueva. La salida no puede existir. Abre después la copia en el juego.

```sh
python3 docs/electronic_warfare/02_implementacion/actualizar_partida.py . "partida.txt" "partida-ew02.txt"
```

## Pruebas de tienda

La prueba de tienda utiliza las definiciones reales de los outfits y un puerto de ensayo en una configuración temporal. Usa un directorio de configuración independiente para cada escenario y las preferencias oficiales de integración, obtenidas del código fuente de Endless Sky 0.11.4. El modo con renderizado es necesario para seleccionar un artículo en la tienda mediante teclado.

```sh
EW_ROOT="$(pwd)"
EW_CONFIG="$(mktemp -d)"
mkdir -p "$EW_CONFIG/plugins/ew02-fixture/data" "$EW_CONFIG/cache"
ln -s "$EW_ROOT" "$EW_CONFIG/plugins/Battlestar-Cyrannus"
cp "$EW_ROOT/docs/electronic_warfare/02_implementacion/pruebas/tienda.txt" "$EW_CONFIG/plugins/ew02-fixture/data/"
cp "$ES_SOURCE/tests/integration/config/preferences.txt" "$EW_CONFIG/preferences.txt"
XDG_CACHE_HOME="$EW_CONFIG/cache" ALSOFT_DRIVERS=null SDL_VIDEODRIVER=offscreen LIBGL_ALWAYS_SOFTWARE=1 \
  "$ES_BINARY" -r "$ES_RESOURCES" -c "$EW_CONFIG" -d --test "EW02 Buy Swap Sell"
```

Otros escenarios reproducibles son `EW02 Legacy Save` y `EW02 License`. Para `EW02 Migrated Save`, convierte la partida `EW02 Fixture Legacy.txt` generada por la primera prueba con la herramienta de copia y coloca la copia como única partida en `saves/` de una configuración limpia.

Para repetir las cinco regresiones de campaña, coloca los archivos de `pruebas/regresion/` y el archivo `tests/integration/config/plugins/integration-tests/data/tests/tests_common.txt` del motor en el mismo `data/` del plugin de pruebas. Usa configuraciones limpias y ejecuta `--test` con los nombres de escenario de [RESULTADOS.md](RESULTADOS.md). Esas regresiones pueden ejecutarse sin `-d`.
