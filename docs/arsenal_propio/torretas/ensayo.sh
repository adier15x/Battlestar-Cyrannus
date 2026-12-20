#!/usr/bin/env bash
# Uso: bash ensayo.sh RUTA_BINARIO FUENTES_ES PLUGIN SALIDA
set -eu
here=$(dirname "$(realpath "$0")")
game=$(realpath "$2")
profile=$(realpath -m "$4")
mkdir -p "$profile/plugins/ZZ/data"
ln -s "$(realpath "$3")" "$profile/plugins/Cyrannus"
if [[ -n "${TORRETAS_TSV:-}" ]]; then
    awk -F '\t' '/^outfitter "Arsenal Stock/ {
        print
        while ((getline line < ENVIRON["TORRETAS_TSV"]) > 0) {
            split(line, fields)
            printf "\t\"%s\"\n", fields[2]
        }
        while (getline && NF) {}
        print ""
        next
    } {print}' "$here/../auditoria/fixtures/campo.txt" >"$profile/plugins/ZZ/data/test.txt"
else
    sed '/^outfitter "Arsenal Stock/,/^$/c\outfitter "Arsenal Stock de Ensayo"\n\t"Falcon Medium Cannon Battery"\n\t"Falcon-P Medium Cannon Battery"\n\t"Jugulator Heavy Cannon Battery"\n\t"Jugulator-P Heavy Cannon Battery"\n\t"Honey Badger Industrial Heavy Cannon Battery"\n' \
        "$here/../auditoria/fixtures/campo.txt" >"$profile/plugins/ZZ/data/test.txt"
fi
cat "$game/tests/integration/config/preferences.txt" > "$profile/preferences.txt"
printf '"window size" 1320 800\n"fullscreen" 0\n"zoom" 100\n"Texture filtering" %s\n' "${FILTRO:-1}" >> "$profile/preferences.txt"
export XDG_CACHE_HOME="$profile/cache" SDL_VIDEODRIVER=x11 ALSOFT_DRIVERS=null
export LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=3 ARSENAL_CAPTURAS="$profile/raw"
"$1" -r "$game" -c "$profile" >"$profile/log" 2>&1
