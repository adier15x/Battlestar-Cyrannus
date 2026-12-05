#!/usr/bin/env bash
# Comprueba los dos inicios, Forgewater y la carga de una partida previa.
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
export ALSOFT_DRIVERS="${ALSOFT_DRIVERS:-null}"
export LIBGL_ALWAYS_SOFTWARE="${LIBGL_ALWAYS_SOFTWARE:-1}"

run_test() {
  local key="$1" name="$2" marker="$3" fixture="${4:-pruebas_puertos.txt}"
  local config="$temp/$key"
  mkdir -p -- "$config/plugins/LivingPortsTests/data"
  ln -s -- "$repo" "$config/plugins/Battlestar-Cyrannus"
  cp -- "$docs/$fixture" "$config/plugins/LivingPortsTests/data/"
  timeout 90 "$engine" --resources "$resources" --config "$config" --test "Living Ports - $name" | tee "$temp/$key.log"
  grep -Fx "$marker" "$temp/$key.log"
}

run_test colonial "colonial dates" LIVING_PORTS_START_COLONIAL_OK
run_test cylon "cylon dates" LIVING_PORTS_START_CYLON_OK
run_test forgewater "Forgewater visit" LIVING_PORTS_FORGEWATER_OK prueba_forgewater.txt
run_test save "saved pilot load" LIVING_PORTS_SAVED_PILOT_OK
