#!/usr/bin/env bash
# Debian 13 amd64. El tercer argumento apunta a la raíz del AppImage extraído.
set -eu
src="$(realpath "$1")/source"
out=$(realpath -m "$2")
lib="$(realpath "$3")/usr/lib"
here=$(dirname "$(realpath "$0")")
obj=$(mktemp -d)
export src obj
find "$src" -name '*.cpp' ! -name main.cpp ! -path '*/windows/*' -print0 |
  xargs -0 -n1 -P4 bash -c '
    file=$1
    name=${file#"$src/"}
    g++ -std=c++20 -O0 -DNDEBUG -fPIC -I"$src" -c "$file" -o "$obj/${name//\//_}.o"
  ' _
g++ -std=c++20 -O0 -DNDEBUG -fPIC -I"$src" -fno-access-control -c "${4:-$here/banco.cpp}" -o "$obj/banco.o"
g++ -o "$out" "$obj"/*.o -L"$lib" -Wl,-rpath-link,"$lib" -pthread \
  -l:libSDL2-2.0.so.0 -l:libGL.so.1 -l:libGLEW.so.2.2 -l:libopenal.so.1 \
  -l:libFLAC++.so.11 -l:libFLAC.so.14 -l:libmad.so.0 -l:libavif.so.16 \
  -l:libpng16.so.16 -l:libjpeg.so.62 -l:libuuid.so.1 -l:libminizip.so -l:libz.so.1
echo "Objetos del motor en $obj"
