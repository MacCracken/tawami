#!/usr/bin/env bash
# reference.sh — writes docs/reference.md: every call and record of both bundles that is for programs, by module, with
# the comments that they have in the code. The gate compares the page with the code (scripts/gates.sh sources).
#
#   bash scripts/reference.sh > docs/reference.md
#
# It is Bash alone, as katachi's, which it was made from: the page has to be the same on every machine.
set -euo pipefail
here=${BASH_SOURCE[0]%/*}
[[ $here != "${BASH_SOURCE[0]}" ]] || here=.
cd "$here/.."
export LC_ALL=C

cat_text() { while IFS= read -r line; do printf '%s\n' "$line"; done; }
cat_text <<'TEXT'
# All calls

Every call and every record that is for programs, in the order of the modules. This page is written from the comments in the code by [`scripts/reference.sh`](../scripts/reference.sh). For a beginning, see the [guides](guides/getting-started.md).

- **An error code** is `TAWAMI_ERR_NONE` (0) or what went wrong. A world keeps its first error, and later calls do nothing then. A call that is refused changes nothing.
- **All numbers are in SI units**: metres, kilograms, seconds, newtons, pascals.
- **Places and directions** are three f64s one after the other, at an address. A turn is a quaternion x, y, z, w, of any length.
- **A point, a body and a head of hair** are numbers from 0 on. A cloth, a rope, a strand and a solid are known by the number of their first point.
- **The modules from `still` on** are only in the second bundle, `dist/tawami-model.cyr`, which needs hisab and katachi.
TEXT

# What programs fill in or hold. All other records that begin with Tawami are the library's own.
records=" TawamiWorld TawamiFabric TawamiSheet TawamiStuff TawamiShape TawamiStrength TawamiAir TawamiFibre TawamiStyle "
records+="TawamiSand TawamiGives TawamiErrorCode TawamiFabricId "

modules=()
inside=0
while IFS= read -r line; do
    if [[ $line == '[lib.model]' ]]; then inside=1; continue; fi
    if [[ $line == ']'* ]]; then inside=0; fi
    if [[ $inside == 1 && $line =~ ^\ +\"(src/[a-z_]+\.cyr)\" ]]; then modules+=("${BASH_REMATCH[1]}"); fi
done < cyrius.cyml

# What a module is about: the first paragraph of its comment, without its name. Puts it into `about`.
about_module() { # about_module <file> <name>
    about=""
    while IFS= read -r line; do
        [[ $line == '#'* && $line != '#' ]] || break
        about+="${about:+ }${line#\# }"
    done < "$1"
    about=${about#"$2.cyr — "}
    about=${about^}
}

# Records, each with what is said above it. Of the world itself only that: what is in it is the library's own.
records_of() { # records_of <file>
    local note="" block name
    while IFS= read -r line; do
        case $line in
            '#'*) note+="$line"$'\n' ;;
            'enum Tawami'* | 'struct Tawami'*)
                name=${line#* }
                name=${name%% *}
                block=$note$line
                if [[ ! $line =~ \}\ *(#.*)?$ ]]; then
                    while IFS= read -r line; do
                        block+=$'\n'$line
                        [[ $line != '}'* ]] || break
                    done
                fi
                if [[ $name == TawamiWorld ]]; then
                    block='# A world, and everything in it. What its fields are is the library'"'"'s own.'$'\n''struct TawamiWorld { … }'
                fi
                [[ $records != *" $name "* ]] || printf '\n```cyrius\n%s\n```\n' "$block"
                note="" ;;
            *) note="" ;;
        esac
    done < "$1"
}

# The calls, each with its comment.
calls() { # calls <file>
    local note="" call
    while IFS= read -r line; do
        case $line in
            '#must_use'* | '#inline'*) ;;
            '#'*)
                line=${line#\#}
                note+="${line# }"$'\n' ;;
            'fn tawami_'*)
                call=$line
                while [[ $call != *'{'* ]]; do
                    IFS= read -r line
                    while [[ $line == ' '* ]]; do line=${line# }; done
                    call+=" $line"
                done
                call=${call%% \{*}
                printf '\n### `%s`\n\n%s' "$call" "$note"
                note="" ;;
            *) note="" ;;
        esac
    done < "$1"
}

for file in "${modules[@]}"; do
    found=$(records_of "$file"; calls "$file")
    [[ -n $found ]] || continue
    name=${file#src/}
    name=${name%.cyr}
    about_module "$file" "$name"
    printf '\n## %s\n\n%s\n%s\n' "$name" "$about" "$found"
done
