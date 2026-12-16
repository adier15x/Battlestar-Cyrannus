#!/usr/bin/env bash
# Ejecuta el analizador y prueba ambas compras iniciales en perfiles temporales.
set -euo pipefail

if [ "$#" -ne 2 ]; then
  printf 'Uso: %s /ruta/a/endless-sky-o-AppRun /ruta/a/recursos\n' "$0" >&2
  exit 2
fi

engine="$(realpath "$1")"
resources="$(realpath "$2")"
docs="$(cd -- "$(dirname -- "$0")" && pwd)"
repo="$(cd -- "$docs/../.." && pwd)"
temp="$(mktemp -d)"
trap 'rm -rf -- "$temp"' EXIT
export SDL_VIDEODRIVER="${SDL_VIDEODRIVER:-offscreen}"
export ALSOFT_DRIVERS="${ALSOFT_DRIVERS:-null}"
export LIBGL_ALWAYS_SOFTWARE="${LIBGL_ALWAYS_SOFTWARE:-1}"

config="$temp/assets"
mkdir -p -- "$config/plugins"
ln -s -- "$repo" "$config/plugins/Battlestar-Cyrannus"
"$engine" --resources "$resources" --config "$config" --parse-assets

for faction in colonial cylon; do
  config="$temp/$faction"
  mkdir -p -- "$config/plugins/CyrannusTests/data"
  ln -s -- "$repo" "$config/plugins/Battlestar-Cyrannus"
  cp -- "$docs/pruebas_inicio.txt" "$config/plugins/CyrannusTests/data/"
  {
    printf '"window size" 960 720\nzoom 100\n'
    sed -n 's/^help "\(.*\)"$/"help: \1" 1/p' "$resources/data/_ui/help.txt"
  } > "$config/preferences.txt"
  # El astillero necesita dibujar la lista para que la selección por teclado funcione.
  if ! timeout 180 "$engine" --resources "$resources" --config "$config" --debug --rng-seed 42 --tq-threads 2 \
      --test "Cyrannus new $faction" > "$temp/$faction.log" 2>&1; then
    tail -n 30 "$temp/$faction.log" >&2
    exit 1
  fi
  grep -Fx "CYRANNUS_START_OK_$faction" "$temp/$faction.log"
done
