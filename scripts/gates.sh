#!/usr/bin/env bash
# gates.sh — every check there is. CI runs this script, a section on a machine.
#
#   bash scripts/gates.sh                  # everything; logs in build/gates/
#   bash scripts/gates.sh x86_64           # a section
#   bash scripts/gates.sh hygiene elf      # some parts
#
# The sections, each of which stands alone:
#
#   sources    hygiene: format, comments, modules, kernels, dist/, programs and examples
#   x86_64     elf: the suites
#   checked    bounds: the suites once more, with checked arrays
#   plain      a room with everything in it, on a processor without AVX2, by qemu
#   fuzz       the fuzzers, with poisoned memory
#   aarch64    the suites, as they are on a machine of that kind, and by qemu elsewhere
#   windows    pe: the suites, by wine
#              These three and elf also run the suites in engine/, which take kiran's released bundles as a game does
#   same       what the suites measured is the same on every target, to the last digit (ADR 0004). On its own it
#              compares what is in build/gates/same
#
# The parts of all sections run at the same time, and share $CORES places for programs, as many as there are processors
# unless you say otherwise. It needs qemu-x86_64 for the processor without AVX2, and qemu-aarch64 and wine for the other
# targets. At home what is missing is skipped by name; with $CI set, as on GitHub, that is a failure.
set -u
cd "$(dirname "$0")/.." || exit 2
OUT=build/gates
SAME=build/gates/same                                # what `same` compares: <target>.told
mkdir -p build/gates/same
export WINEDEBUG=-all
CORES=${CORES:-$(nproc)}
# How a suite for aarch64 is made: as it is on such a machine, and on any other one for qemu.
ARM=qemu-aarch64
ARM_FLAGS=(--aarch64)
if [ "$(uname -m)" = aarch64 ]; then ARM=""; ARM_FLAGS=(); fi

have() { command -v "$1" > /dev/null; }
bad() { echo "FAILED: $*"; exit 1; }
skip() { [ -z "${CI:-}" ] || bad "$* is needed here"; echo "SKIPPED: no $*"; }

# The places for programs: as many letters in a pipe as may run at the same time. Who runs one takes a letter out, and
# puts it back.
[ -p build/gates/places ] || mkfifo build/gates/places || exit 2
exec 8<> build/gates/places
printf '%*s' "$CORES" '' | tr ' ' 'x' >&8

each() { # each <function> <things>...: the function for every thing, as many at a time as there are places
    local what=$1 one jobs=() failed=0
    shift
    for one in "$@"; do
        read -r -n 1 -u 8
        ( trap 'printf x >&8' EXIT; "$what" "$one" ) & jobs+=($!)
    done
    for one in "${jobs[@]}"; do wait "$one" || failed=1; done
    [ $failed -eq 0 ] || exit 1
}

# ── the sources ─────────────────────────────────────────────────────────────────────────────────────────────────────

clean() { # clean <file>: what `cyrius audit` asks for: its form, no line too long, and a comment for every function
    cyrius fmt --check "$1" > /dev/null 2>&1 || bad "format of $1"
    ! cyrius lint "$1" 2>&1 | grep 'warn line' || bad "lint of $1"
    ! cyrius doc --check "$1" 2>&1 | grep 'undocumented:' || bad "a function without a comment in $1"
}
built() { # built <file> <to>: it compiles without a warning
    # Those that take the second bundle get hisab, katachi and dravya in front of it, and the flag its wind from pavan.
    cyrius build --features model,wind,stuff "$1" "$2" > "$2.log" 2>&1 || { tail -5 "$2.log"; bad "building $1"; }
    ! grep 'warning:' "$2.log" || bad "warnings in $1"
}
program() { built "$1" "$OUT/program-$(basename "$1" .cyr)"; }
example() { # example <file>: it uses the bundle, as a user gets it, and prints what is written beside it
    local to
    to="$OUT/example-$(basename "$1" .cyr)"
    cyrius fmt --check "$1" > /dev/null 2>&1 || bad "format of $1"
    built "$1" "$to"
    "$to" | diff - "${1%.cyr}.out" || bad "$1 prints something else"
}
part_hygiene() {
    cyrius deps --verify > "$OUT/deps.log" 2>&1 || { tail -5 "$OUT/deps.log"; bad "cyrius.lock"; }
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
        skip "python3 or binutils, to write the kernels anew"
    fi
    # docs/reference.md is what the comments say.
    bash scripts/reference.sh > "$OUT/reference.md" && diff "$OUT/reference.md" docs/reference.md > "$OUT/reference.diff" \
        || { head -12 "$OUT/reference.diff"; bad "docs/reference.md: bash scripts/reference.sh > docs/reference.md"; }
    # Each public call is tried with odd numbers and without memory (tests/every.cyr).
    local call
    for call in $(grep -ohE '^fn tawami_[a-z_0-9]+' src/*.cyr | sed 's/^fn //') ; do
        case $call in tawami_init | tawami_drop) continue ;; esac        # which make and end the world that is tried
        grep -q "return \"$call\"; }" tests/every.cyr tests/every-model.cyr || bad "$call isn't among the calls of tests/every.cyr"
    done
    cyrius distlib --all --check > "$OUT/dist.log" 2>&1 || { tail -5 "$OUT/dist.log"; bad "dist/ is not current"; }
    each clean src/*.cyr programs/*.cyr tests/*.*cyr engine/src/*.cyr engine/tests/*.*cyr engine/programs/*.cyr
    each program programs/*.cyr
    each example docs/examples/*.cyr
}

# ── the suites ──────────────────────────────────────────────────────────────────────────────────────────────────────

suites() { # suites <target> [flags...]: every suite, each with a log of its own
    local target=$1 dir="build/gates/$1" f
    shift
    local flags=("$@")
    mkdir -p "$dir"
    rm -f "build/gates/${target:?}"/*.log            # a suite that is gone must not be counted
    suite() {
        local log name
        name=$(basename "$1" .tcyr)
        log="$dir/$name.log"
        cyrius test "${flags[@]}" "$1" > "$log" 2>&1 || { grep -E 'FAIL|error' "$log" | head -10; bad "$name on $target"; }
        grep -q 'passed, 0 failed (' "$log" || { tail -5 "$log"; bad "$name didn't run on $target"; }
        ! grep 'warning:' "$log" || bad "warnings in $name on $target"
    }
    each suite tests/*.tcyr
    for f in "$dir"/*.log; do
        basename "$f" .log
        tr -d '\r' < "$f" | grep -E '^    .*: '
    done > "$SAME/$target.told"
    cat "$dir"/*.log | tr -d '\r' | awk '/^[0-9]+ passed, [0-9]+ failed \([0-9]+ total\)/ { s += $1 } END { print s " checks" }'
}
# The suites of engine/: cloth in kiran, a small project of its own.
engine() { # engine <target> [flags...]
    local target=$1 dir="$PWD/build/gates/engine-$1" f
    shift
    local flags=("$@")
    mkdir -p "$dir"
    rm -f "$dir"/*.log
    scene() {
        local log name
        name=$(basename "$1" .tcyr)
        log="$dir/$name.log"
        (cd engine && cyrius test "${flags[@]}" "tests/$name.tcyr") > "$log" 2>&1 \
            || { grep -E 'FAIL|error' "$log" | head -10; bad "$name of engine/ on $target"; }
        grep -q 'passed, 0 failed (' "$log" || { tail -5 "$log"; bad "$name of engine/ didn't run on $target"; }
    }
    each scene engine/tests/*.tcyr
    for f in "$dir"/*.log; do
        basename "$f" .log
        tr -d '\r' < "$f" | grep -E '^    .*: '
    done > "$SAME/engine-$target.told"
    cat "$dir"/*.log | tr -d '\r' | awk '/^[0-9]+ passed, [0-9]+ failed \([0-9]+ total\)/ { s += $1 } END { print s " checks of cloth in kiran" }'
}
part_elf() { suites elf && engine elf; }
part_bounds() { suites bounds --bounds; }
part_aarch64() { if [ -z "$ARM" ] || have "$ARM"; then suites aarch64 "${ARM_FLAGS[@]}" && engine aarch64 "${ARM_FLAGS[@]}"; else skip "$ARM"; fi; }
# Where Wine's server is. Many systems keep it outside of the PATH: Ubuntu 24.04 as /usr/lib/wine/wineserver64, and 26.04 in
# /usr/lib/x86_64-linux-gnu/wine.
server_of_wine() {
    command -v wineserver || find /usr/lib /usr/lib64 /usr/libexec /opt -name 'wineserver*' -type f -perm -u+x 2> /dev/null | sort | head -1
}
part_pe() {
    if ! have wine; then skip wine; return; fi
    # A Wine of its own, with a server that stays until the part ends (katachi's gate says why). Without one, a suite that
    # starts while the server is leaving ends at once, and says nothing.
    WINESERVER=$(server_of_wine)
    [ -n "$WINESERVER" ] || bad "there is a wine, but no wineserver was found"
    export WINESERVER WINEPREFIX="$PWD/$OUT/wine"
    [ -f "$WINEPREFIX/system.reg" ] || { mkdir -p "$WINEPREFIX" && wine wineboot -i > /dev/null 2>&1; }
    "$WINESERVER" -w
    "$WINESERVER" -p || bad "$WINESERVER doesn't stay"
    trap '"$WINESERVER" -k' EXIT
    suites pe --win && engine pe --win
}
# On a processor without AVX2 no kernel may run (ADR 0026), and the same comes out. One that did would end the program.
plainly() { # plainly <program>
    local to
    to="$OUT/plain-$(basename "$1" .cyr)"
    built "$1" "$to"
    "$to" > "$to.with" || bad "$1"
    qemu-x86_64 -cpu Nehalem "$to" > "$to.without" || { tail -3 "$to.without"; bad "$1 without AVX2"; }
    diff "$to.with" "$to.without" || bad "$1 prints something else without AVX2"
    echo "$(grep -c 'bits:' "$to.with") states of 10 worlds, to the last bit"
}
part_plain() { if have qemu-x86_64; then each plainly tests/room.cyr; else skip qemu-x86_64; fi; }
fuzzer() { # fuzzer <file>
    local log
    log="$OUT/fuzz/$(basename "$1" .fcyr).log"
    cyrius fuzz --poison "$1" > "$log" 2>&1 || { tail -5 "$log"; bad "fuzzing, $1"; }
    ! grep 'warning:' "$log" || bad "warnings in $1"
    grep -q 'fuzz: [0-9]' "$log" || { tail -5 "$log"; bad "$1 says nothing"; }
}
part_fuzz() {
    mkdir -p build/gates/fuzz
    rm -f build/gates/fuzz/*.log
    each fuzzer tests/*.fcyr
    grep -ohE 'fuzz: [0-9].*' "$OUT"/fuzz/*.log | sed 's/fuzz: //'
}

# ── the same everywhere ─────────────────────────────────────────────────────────────────────────────────────────────

# Every number that a target measured is that of x86_64. A list that isn't there is left out at home.
part_same() {
    local one failed=0
    for one in bounds aarch64 pe engine-aarch64 engine-pe; do
        local first=elf
        [ "${one#engine-}" = "$one" ] || first=engine-elf
        if [ ! -s "$SAME/$first.told" ] || [ ! -s "$SAME/$one.told" ]; then skip "numbers of $one or $first"; continue; fi
        if diff "$SAME/$first.told" "$SAME/$one.told" > "$OUT/$one.diff"; then
            echo "$one: $(grep -c '^    ' "$SAME/$one.told") numbers, to the last digit"
        else
            echo "FAILED: $one measured something else than x86_64"
            head -6 "$OUT/$one.diff"
            failed=1
        fi
    done
    return $failed
}

report() { # report <part> <how it ended>: what it said
    if [ "$2" = 0 ]; then echo "=== $1: ok"; else
        echo "=== $1: FAILED"
        FAILED=1
        # On GitHub also as a note on the run, which can be read without signing in; the log can't.
        [ -z "${GITHUB_ACTIONS:-}" ] || echo "::error title=$1::$(tail -12 "$OUT/$1.out" | tr -d '\r' | sed 's/%/%25/g' | sed ':a;N;$!ba;s/\n/%0A/g')"
    fi
    sed 's/^/    /' "$OUT/$1.out"
}

FAILED=0
PARTS=()
SAME_TOO=0
[ $# -gt 0 ] || set -- sources x86_64 checked plain fuzz aarch64 windows same
for p in "$@"; do
    case $p in
        sources) PARTS+=(hygiene) ;;
        x86_64) PARTS+=(elf) ;;
        checked) PARTS+=(bounds) ;;
        windows) PARTS+=(pe) ;;
        same) SAME_TOO=1 ;;
        *) if declare -F "part_$p" > /dev/null; then PARTS+=("$p"); else echo "gates.sh: there is no section or part '$p'" >&2; exit 2; fi ;;
    esac
done
if [ ${#PARTS[@]} -gt 0 ]; then
    rm -f build/gates/same/*.told                    # so that nothing older is compared
    cyrius deps --features model,wind,stuff > "$OUT/resolve.log" 2>&1 || { tail -5 "$OUT/resolve.log"; exit 1; }
    case " ${PARTS[*]} " in *" elf "* | *" aarch64 "* | *" pe "*)
        (cd engine && cyrius deps --features sound) > "$OUT/engine.log" 2>&1 || { tail -5 "$OUT/engine.log"; exit 1; } ;;
    esac
fi
PIDS=()
for p in "${PARTS[@]}"; do
    ("part_$p") > "$OUT/$p.out" 2>&1 &
    PIDS+=($!)
done
for i in "${!PARTS[@]}"; do
    wait "${PIDS[$i]}"
    report "${PARTS[$i]}" $?
done
if [ $SAME_TOO = 1 ]; then
    (part_same) > "$OUT/same.out" 2>&1
    report same $?
fi
exit $FAILED
