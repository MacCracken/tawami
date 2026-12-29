# 016 — What a kernel counts on

`src/fours.cyr` has machine code for the hottest loops ([ADR 0026](../adr/0026-four-at-a-time-in-machine-code.md)), written by `scripts/fours.py`. It takes some things for granted that the code in Cyrius around it has to keep.

- **The places of fields.** `TawamiClose`, `TawamiHold`, `TawamiLow` and `TawamiTile` are laid out in rows of 32 bytes, and `TawamiPair` and `TawamiPatch` have 56 and 24. The script has these numbers, not the names. The tests notice when they don't agree.
- **No two of a four share a point.** All four are read before anything is written. The one exception is wanted: where a four isn't full, its first one stands in for those that are missing, with `_TAWAMI_AGAIN` in its number. Then two of them read the same, work out the same, and write the same. Whoever goes through a list one by one, or counts, leaves those out.
- **Of a patch's points the first counts.** A thread on a body is a face whose last corner is its first one, with no part in it. The kernels write the corners from the last to the first, so that what the last one leaves unchanged doesn't undo the first.
- **There is more behind the end.** A kernel for lists may read up to three words, and the one for the boxes of tiles seven, behind the last one. Whoever makes the list makes that room, and fills it with what does no harm.
- **What it needs lies on a desk**: `_TAWAMI_DESK` words of the caller, from a line of 64 bytes on, with each number four times. It also puts things aside there. Two kernels that run by turns, one of which needs what it left, have a desk each.
- **On Windows a caller finds `rsi`, `rdi` and `xmm6` to `xmm15` as they were.** The script adds that by itself.

**How to write one**: put it into `scripts/fours.py` with the words of the loop in Cyrius beside it, operation by operation. `a + b + c` is `(a + b) + c`, and `-a·b/c` is `((-a)·b)/c`. Both sides of a branch are worked out, and `pick(mask, yes, no)` takes one. `more(a, b)` is `a > b ? a : b`, which isn't the same as the other way round when both are 0 or one is no number. What lives across a jump needs a `slot`. Then `python3 scripts/fours.py`, and a test that sends random things both ways: `tests/fours.tcyr` for a kernel with branches, or the fuzzers, which move every world without kernels first.

**What went wrong on the way**, all of it found by such tests within minutes: a place in memory that was given to somebody else one instruction too early; a number and a word of the same name on one desk; a list that a kernel ran past, because it stops only at four that are all behind the end; and pointers with a type, whose sums count in records.
