#!/usr/bin/env bash
# Lets ayatsuri's sample person walk in a cape, in a world of kiran's: bash clothes.sh
#
# It needs an ayatsuri that goes with kiran 2.0.1, as 0.9.0 does. Its part for kiran (tests/kiran/src/movement.cyr) goes
# into kiran as a bundle, and no release has that yet. So both come from the folder beside tawami, or from where
# $AYATSURI says, with the person.glb that docs/examples/models/person.cyr writes there. It ends with 77 when something
# isn't there.
set -euo pipefail
cd "$(dirname "$0")"
from=${AYATSURI:-../../ayatsuri}
person=$(find "$from/build" "$from/tests" -name person.glb 2> /dev/null | head -1)
for one in "$from/dist/ayatsuri.cyr" "$from/tests/kiran/src/movement.cyr" "$person"; do
    [ -n "$one" ] && [ -f "$one" ] || { echo "clothes.sh: no ayatsuri with its person.glb in $from" >&2; exit 77; }
done
grep -q "fn ayatsuri_capsules_tick" "$from/dist/ayatsuri.cyr" || { echo "clothes.sh: that ayatsuri has no capsules yet" >&2; exit 77; }
mkdir -p build/figure
cp "$from/dist/ayatsuri.cyr" "$from/tests/kiran/src/movement.cyr" "$person" build/figure/
cyrius build programs/clothes.cyr build/clothes > build/clothes.log 2>&1 || { grep -A3 error build/clothes.log | head -20 >&2; exit 1; }
./build/clothes
