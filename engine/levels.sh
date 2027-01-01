#!/usr/bin/env bash
# Tries the words `cloth` and `rope` of levels in a copy of kiran 2.0.0 that has them (kiran/words.patch): bash levels.sh
#
# The copy comes from the folder beside tawami, or where $KIRAN says, and goes into build/. Nothing is changed there.
# Without one it ends with 77.
set -euo pipefail
cd "$(dirname "$0")"
from=${KIRAN:-../../kiran}
git -C "$from" rev-parse -q --verify refs/tags/2.0.0 > /dev/null 2>&1 || { echo "levels.sh: no kiran with a tag 2.0.0 in $from" >&2; exit 77; }
[ -f lib/kiran-physics-3d.cyr ] || cyrius deps --features sound > /dev/null
rm -rf build/kiran build/levels
mkdir -p build/levels/src build/levels/lib build/levels/build
git -c advice.detachedHead=false clone -q -b 2.0.0 "$from" build/kiran
git -C build/kiran apply ../../kiran/words.patch
(cd build/kiran && cyrius distlib > ../levels/distlib.log 2>&1)
cp lib/*.cyr build/levels/lib/
cp build/kiran/dist/kiran.cyr build/levels/lib/
cp src/cloth.cyr src/cloth_bodies.cyr kiran/cloth_scene.cyr tests/scene.cyr build/levels/src/
cp kiran/levels.tcyr build/levels/src/levels.cyr
sed -n '1,/^stdlib = /p' cyrius.cyml | sed 's|^entry = .*|entry = "src/levels.cyr"|; s|^output = .*|output = "build/levels"|; s|"string"|"assert", "bench", "string"|' > build/levels/cyrius.cyml
cd build/levels
cyrius build src/levels.cyr build/levels > build.log 2>&1 || { grep -A3 error build.log | head -30 >&2; exit 1; }
./build/levels
