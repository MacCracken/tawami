#!/usr/bin/env bash
# Puts a program of programs/ together that draws on a graphics card, and runs it: kiran's scripts/graphics.sh, with its
# released bundles.
#
#     bash picture.sh flag
#
# Needed are gcc, objcopy, git and mabda beside tawami (or where $MABDA says), with the library that its deps/fetch-wgpu.sh gets.
set -euo pipefail
cd "$(dirname "$0")"
name=${1:?which one of programs/}
mabda=${MABDA:-../../mabda}
library="$mabda/deps/wgpu-native"
[ -f "$library/lib/libwgpu_native.a" ] || { echo "picture.sh: no $library/lib/libwgpu_native.a: run mabda's deps/fetch-wgpu.sh" >&2; exit 77; }
mkdir -p build/gpu
tag=4.5.4                                                  # of mabda, as kiran 2.0.0 and soorat 2.4.1 name it
take() { # take <library> <tag> <bundle>: from what cyrius has fetched, or from the folder beside tawami
    local there="$HOME/.cyrius/deps/$1/$2/dist/$3"
    if [ -f "$there" ]; then cp "$there" build/gpu/; else git -C "../../$1" show "$2:dist/$3" > "build/gpu/$3"; fi
}
take soorat 2.4.1 soorat-gpu-gltf.cyr
take kiran 2.0.0 kiran-rendering.cyr
git -C "$mabda" show "$tag:deps/wgpu_main.c" > build/gpu/starter.c
gcc -c build/gpu/starter.c -I"$mabda/deps" -I"$library/include" -O2 -o build/gpu/starter.o
{
    echo "object;"
    for leaf in $(sed -n '/^\[deps\]/,/^$/s/^stdlib = \[\(.*\)\]/\1/p' cyrius.cyml | tr -d '",') args mmap dynlib sakshi tagged chrono thread_local assert; do
        echo "include \"lib/$leaf.cyr\""
    done | awk '!seen[$0]++'
    echo "include \"programs/$name.cyr\""
} > "build/$name.unit.cyr"
cycc < "build/$name.unit.cyr" > "build/$name.o" 2> "build/$name.log" || { grep -v '^note' "build/$name.log" | head -30 >&2; exit 1; }
# These have the names of functions in C's library, which the graphics library calls.
objcopy -L memcpy -L memset -L memchr -L strlen -L strchr -L strstr -L memeq -L atoi -L print_num -L println "build/$name.o"
gcc build/gpu/starter.o "build/$name.o" "$library/lib/libwgpu_native.a" -lpthread -ldl -lm -o "build/$name"
"./build/$name"
