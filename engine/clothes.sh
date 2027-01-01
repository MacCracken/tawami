#!/usr/bin/env bash
# Lets ayatsuri's sample person walk in a cape, in a world of kiran's: bash clothes.sh
#
# ayatsuri has what this needs since 0.6.0, and its part for kiran (tests/kiran/src/movement.cyr) goes into kiran as a
# bundle. Until both are released it takes them from the folder beside tawami, or where $AYATSURI says, and ends with 77
# when they aren't there.
set -euo pipefail
cd "$(dirname "$0")"
from=${AYATSURI:-../../ayatsuri}
person=$(find "$from/build" "$from/tests" -name person.glb 2> /dev/null | head -1)
for one in "$from/dist/ayatsuri.cyr" "$from/tests/kiran/src/movement.cyr" "$person"; do
    [ -n "$one" ] && [ -f "$one" ] || { echo "clothes.sh: no ayatsuri 0.6.0 with its person.glb in $from" >&2; exit 77; }
done
grep -q "fn ayatsuri_capsules_tick" "$from/dist/ayatsuri.cyr" || { echo "clothes.sh: that ayatsuri has no capsules yet" >&2; exit 77; }
mkdir -p build/figure
cp "$from/dist/ayatsuri.cyr" "$from/tests/kiran/src/movement.cyr" "$person" build/figure/
cyrius build programs/clothes.cyr build/clothes > build/clothes.log 2>&1 || { grep -A3 error build/clothes.log | head -20 >&2; exit 1; }
./build/clothes
