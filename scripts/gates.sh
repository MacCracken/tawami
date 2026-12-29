#!/usr/bin/env bash
# gates.sh — every check there is. CI runs this script whole.
#
#   bash scripts/gates.sh                  # everything; logs in build/gates/
#   bash scripts/gates.sh hygiene elf      # some parts
#
# The parts run at the same time: hygiene, elf, bounds, aarch64, pe, plain and fuzz. It needs qemu-aarch64 and wine for the
# other targets, and qemu-x86_64 for a processor without AVX2; what is missing is skipped by name. After them, `same` compares what the suites measured on each target, to the
# last digit (ADR 0004).
set -u
cd "$(dirname "$0")/.." || exit 2
OUT=build/gates
mkdir -p "$OUT"
export WINEDEBUG=-all

have() { command -v "$1" > /dev/null; }
bad() { echo "FAILED: $*"; exit 1; }

part_hygiene() {
    local f
    cyrius deps --verify > "$OUT/deps.log" 2>&1 || { tail -5 "$OUT/deps.log"; bad "cyrius.lock"; }
    for f in src/*.cyr programs/*.cyr tests/*.*cyr; do
        cyrius fmt --check "$f" > /dev/null 2>&1 || bad "format of $f"
        # The same as `cyrius audit` asks for: no line is too long, and every function has a comment.
        ! cyrius lint "$f" 2>&1 | grep 'warn line' || bad "lint of $f"
        ! cyrius doc --check "$f" 2>&1 | grep 'undocumented:' || bad "a function without a comment in $f"
    done
    # src/lib.cyr and [lib] name the same modules in the same order.
    listed() { sed -n "/^\[$1\]/,/^\]/s/^    \"\(.*\)\",\$/\1/p" cyrius.cyml; }
    included() { sed -n 's/^include "\(.*\)"$/\1/p' "$1"; }
    diff <(included src/lib.cyr) <(listed lib) || bad "src/lib.cyr and [lib] differ"
    diff <(included src/lib.cyr; included src/model.cyr | grep -v '^src/lib.cyr$') <(listed 'lib\.model') \
        || bad "src/model.cyr and [lib.model] differ"
    # The kernels are what the script writes (ADR 0026).
    if have python3 && have as && have objdump; then
        python3 scripts/fours.py --check || bad "src/fours.cyr or src/more.cyr"
    else
        echo "SKIPPED: the kernels weren't written anew, for want of python3 or binutils"
    fi
    cyrius distlib --all --check > "$OUT/dist.log" 2>&1 || { tail -5 "$OUT/dist.log"; bad "dist/ is not current"; }
    # The examples use the bundle, as a user gets it, and print what is written beside them.
    for f in docs/examples/*.cyr; do
        cyrius fmt --check "$f" > /dev/null 2>&1 || bad "format of $f"
        # Those that take the second bundle get hisab, katachi and dravya in front of it, and the flag its wind from pavan.
        cyrius build --features model,wind,stuff "$f" "$OUT/example" > "$OUT/example.log" 2>&1 || { tail -5 "$OUT/example.log"; bad "building $f"; }
        ! grep 'warning:' "$OUT/example.log" || bad "warnings in $f"
        "$OUT/example" | diff - "${f%.cyr}.out" || bad "$f prints something else"
    done
}

suites() { # suites <name> [flags...]: every suite at the same time, each with a log of its own
    local name=$1 dir="$OUT/$1" f jobs=() names=() i
    shift
    mkdir -p "$dir"
    rm -f "$dir"/*.log                               # a suite that is gone must not be counted
    : > "$OUT/$name.told"
    for f in tests/*.tcyr; do
        cyrius test "$@" "$f" > "$dir/$(basename "$f" .tcyr).log" 2>&1 & jobs+=($!)
        names+=("$(basename "$f" .tcyr)")
    done
    for i in "${!jobs[@]}"; do
        wait "${jobs[$i]}" || { grep -E 'FAIL|error' "$dir/${names[$i]}.log" | head -10; bad "${names[$i]} on $name"; }
        grep -q 'passed, 0 failed (' "$dir/${names[$i]}.log" || bad "${names[$i]} didn't run on $name"
        ! grep 'warning:' "$dir/${names[$i]}.log" || bad "warnings in ${names[$i]} on $name"
        { echo "${names[$i]}"; tr -d '\r' < "$dir/${names[$i]}.log" | grep -E '^    .*: '; } >> "$OUT/$name.told"
    done
    cat "$dir"/*.log | tr -d '\r' | awk '/^[0-9]+ passed, [0-9]+ failed \([0-9]+ total\)/ { s += $1 } END { print s " checks" }'
}
part_elf() { suites elf; }
part_bounds() { suites bounds --bounds; }
part_aarch64() { if have qemu-aarch64; then suites aarch64 --aarch64; else echo "SKIPPED: no qemu-aarch64"; fi; }
# Where Wine's server is. Many systems keep it outside of the PATH: Ubuntu 24.04 as /usr/lib/wine/wineserver64, and 26.04 in
# /usr/lib/x86_64-linux-gnu/wine.
server_of_wine() {
    command -v wineserver || find /usr/lib /usr/lib64 /usr/libexec /opt -name 'wineserver*' -type f -perm -u+x 2> /dev/null | sort | head -1
}
part_pe() {
    if ! have wine; then echo "SKIPPED: no wine"; return; fi
    # A Wine of its own, with a server that stays until the part ends (katachi's gate says why). Without one, a suite that
    # starts while the server is leaving ends at once, and says nothing.
    WINESERVER=$(server_of_wine)
    [ -n "$WINESERVER" ] || bad "there is a wine, but no wineserver was found"
    export WINESERVER WINEPREFIX="$PWD/$OUT/wine"
    [ -f "$WINEPREFIX/system.reg" ] || { mkdir -p "$WINEPREFIX" && wine wineboot -i > /dev/null 2>&1; }
    "$WINESERVER" -w
    "$WINESERVER" -p || bad "$WINESERVER doesn't stay"
    trap '"$WINESERVER" -k' EXIT
    suites pe --win
}
# On a processor without AVX2 no kernel may run (ADR 0026), and the same comes out. One that did would end the program.
part_plain() {
    local e jobs=()
    if ! have qemu-x86_64; then echo "SKIPPED: no qemu-x86_64"; return; fi
    mkdir -p "$OUT/plain"
    for e in chain cloth table napkin; do
        (cyrius build "docs/examples/$e.cyr" "$OUT/plain/$e" > "$OUT/plain/$e.log" 2>&1 \
            && qemu-x86_64 -cpu Nehalem "$OUT/plain/$e" | diff - "docs/examples/$e.out" > "$OUT/plain/$e.diff") & jobs+=($!)
    done
    for e in chain cloth table napkin; do
        wait "${jobs[0]}" || { tail -5 "$OUT/plain/$e.log" "$OUT/plain/$e.diff"; bad "$e without AVX2"; }
        jobs=("${jobs[@]:1}")
    done
    echo "4 examples"
}
part_fuzz() {
    local f log jobs=() logs=() i
    for f in tests/*.fcyr; do
        log="$OUT/fuzz-$(basename "$f" .fcyr).log"
        cyrius fuzz --poison "$f" > "$log" 2>&1 & jobs+=($!)
        logs+=("$log")
    done
    for i in "${!jobs[@]}"; do
        wait "${jobs[$i]}" || { tail -5 "${logs[$i]}"; bad "fuzzing, ${logs[$i]}"; }
        ! grep 'warning:' "${logs[$i]}" || bad "warnings in ${logs[$i]}"
        grep -oE 'fuzz: [0-9].*' "${logs[$i]}" | sed 's/fuzz: //'
    done
}

PARTS=("$@")
[ $# -gt 0 ] || PARTS=(hygiene elf bounds aarch64 pe plain fuzz)
cyrius deps --features model,wind,stuff > "$OUT/resolve.log" 2>&1 || { tail -5 "$OUT/resolve.log"; exit 1; }
PIDS=()
for p in "${PARTS[@]}"; do
    declare -F "part_$p" > /dev/null || { echo "gates.sh: there is no part '$p'" >&2; exit 2; }
    ("part_$p") > "$OUT/$p.out" 2>&1 &
    PIDS+=($!)
done
FAILED=0
RAN=" ${PARTS[*]} "
for i in "${!PARTS[@]}"; do
    if wait "${PIDS[$i]}"; then echo "=== ${PARTS[$i]}: ok"; else echo "=== ${PARTS[$i]}: FAILED"; FAILED=1; fi
    sed 's/^/    /' "$OUT/${PARTS[$i]}.out"
done
# Every number that a suite measured, on every target that ran just now.
for t in bounds aarch64 pe; do
    [[ $RAN == *" elf "* && $RAN == *" $t "* ]] || continue
    ! grep -q SKIPPED "$OUT/$t.out" || continue
    if [ -s "$OUT/elf.told" ] && diff "$OUT/elf.told" "$OUT/$t.told" > "$OUT/$t.diff"; then
        echo "=== same on $t: $(grep -c '^    ' "$OUT/$t.told") numbers, to the last digit"
    else
        echo "=== same on $t: FAILED"
        head -5 "$OUT/$t.diff"
        FAILED=1
    fi
done
exit $FAILED
