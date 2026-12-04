#!/usr/bin/env bash
# Ejecuta el analizador y las dos pruebas de inicio en perfiles temporales.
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
  timeout 90 "$engine" --resources "$resources" --config "$config" --test "Cyrannus new $faction" | tee "$temp/$faction.log"
  grep -Fx "CYRANNUS_START_OK_$faction" "$temp/$faction.log"
done
