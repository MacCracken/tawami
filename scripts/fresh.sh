#!/usr/bin/env bash
# fresh.sh — before a release: takes tawami from a copy of this repository by a tag, as a stranger's project does, and
# builds an example with each bundle. Only what is committed counts.
#
#   bash scripts/fresh.sh
#
# cyrius keeps what it has fetched by name and version, whatever it came from. A trial that calls itself 0.7.0 would
# stay there in place of the real one, for every project on this machine, and it did. So this has a cache of its own,
# under build/, and the tag isn't a version either.
set -euo pipefail
cd "$(dirname "$0")/.."
here=$PWD
out=$here/build/fresh
home=${CYRIUS_HOME:-$HOME/.cyrius}
rm -rf "${out:?}"
mkdir -p "$out/home/deps"
for one in "$home"/*; do [ "$(basename "$one")" = deps ] || ln -s "$one" "$out/home/"; done
export CYRIUS_HOME=$out/home

git clone -q --no-hardlinks "$here" "$out/tawami"
tag=trial-$(git rev-parse --short HEAD)
git -C "$out/tawami" tag "$tag"
pin=$(sed -n 's/^cyrius = "\(.*\)"$/\1/p' cyrius.cyml)
stdlib=$(sed -n '/^\[deps\]/,/^$/s/^stdlib = //p' cyrius.cyml)
version_of() { sed -n "/^\[deps.$1\]/,/^\$/s/^tag = \"\(.*\)\"/\1/p" cyrius.cyml; }
named() { # named <library> <tag>: its lines in a manifest
    printf '[deps.%s]\ngit = "https://github.com/MacCracken/%s.git"\ntag = "%s"\nmodules = ["dist/%s.cyr"]\n\n' "$1" "$1" "$2" "$1"
}
# hisab is the one that katachi brings (cyrius.lock).
hisab=$(awk '$1 == "commit" && $3 == "hisab" { print $5 }' cyrius.lock)

project() { # project <bundle> <example>
    local d=$out/$2
    mkdir -p "$d/src"
    {
        printf '[package]\nname = "fresh"\nversion = "0.1.0"\ncyrius = "%s"\n\n' "$pin"
        printf '[build]\nentry = "src/main.cyr"\noutput = "build/fresh"\n\n[deps]\nstdlib = %s\n\n' "$stdlib"
        if [ "$1" = tawami-model ]; then
            named hisab "$hisab"
            named katachi "$(version_of katachi)"
            named dravya "$(version_of dravya)"
        fi
        printf '[deps.tawami]\ngit = "file://%s/tawami"\ntag = "%s"\nmodules = ["dist/%s.cyr"]\n' "$out" "$tag" "$1"
    } > "$d/cyrius.cyml"
    sed '/^include /d' "docs/examples/$2.cyr" > "$d/src/main.cyr"
    cd "$d"
    cyrius deps > deps.log 2>&1 || { tail -5 deps.log; exit 1; }
    cyrius build > build.log 2>&1 || { grep -A3 error build.log | head; exit 1; }
    ! grep warning: build.log || exit 1
    ./build/fresh | diff - "$here/docs/examples/$2.out" || { echo "FAILED: $2 prints something else"; exit 1; }
    echo "$1: $2 is as it should be, from $(sed -n 's/^# Version: //p' "lib/$1.cyr" | head -1) at $tag"
    cd "$here"
}
project tawami thrown
project tawami-model stool
