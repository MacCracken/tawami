# 0026 — The hottest loops do four things at a time, in machine code

**Status**: Accepted
**Date**: 2026-12-29

## Context

0.2.0 is to do a frame of 1,024 points in 4 ms with eight threads, contact included. With threads ([ADR 0019](0019-a-crew-that-waits-for-tasks.md)), rounds ([ADR 0020](0020-contacts-in-rounds.md)) and tiles ([ADR 0024](0024-tiles-say-who-is-near.md)) it came to 9 to 11 ms where cloth touches cloth. One thread had 35 to 45 ms of work there, so even eight that share it evenly would have needed more than 4.

The work itself is slow. The compiler keeps every number in memory between two operations, so a spring takes some 150 cycles for what a processor can do in 40, and in 10 when it does four springs side by side. The compiler's verbs for rows of numbers go from memory to memory as well. They pay where a row is long, as in the last calculation ([ADR 0022](0022-packs-for-the-last-calculation.md)), and hardly for four numbers.

## Decision

**The loops that take the time have a kernel each: machine code for x86-64 with AVX2, which does four things at a time and keeps them in registers.** Springs, bends and twists; contacts with bodies and between cloths; the search and its tiles; and what is done for all points.

**The loop in Cyrius stays, and says what is right.** A kernel does the same operations in the same order for each of the four, so it gives the same bits. The loop runs where there is no AVX2, on aarch64 too, and for whatever is out of the ordinary: a kernel stops before four of which one is. `w.fours = 0` switches all kernels off, for the tests.

**Nobody writes machine code by hand.** `scripts/fours.py` has each kernel as sums and products, 10 to 60 lines, gives them registers, and checks each instruction: that what it reads is what was meant. It writes `src/fours.cyr`, and the gate makes sure that this is what it writes.

**Rules and contacts stand in fours that have no point in common** (`_tawami_in_fours`, `_tawami_sort_out`). In a strip each comes after all that it depends on, so it is as if they were done one by one in the old order. In a seam they go by colors: as they were made, each waited for the one before it. Where a four isn't full, its first one stands in for the missing ones, and does the same twice.

**Less waiting, as the work between two waits is so much less now.** A round of contacts is handed to other threads only when it has more than some fours. Two loops over all points that follow each other are one job. The desk on which a kernel finds its numbers stays laid for a whole pass. A search notes each pair in 32 bytes, and writes the record of 256 once, at its place.

## Consequences

- **Positive** — A frame takes a fifth to a third of the instructions that it took. With one thread it takes a fifth to a quarter of the time, and with eight 3.2 to 3.7 ms where cloth touches cloth, in place of 9 ([speed](../development/state.md#speed)). It counts most where a game has only one or two cores for cloth.
- **Positive** — The bits are those of the loops in Cyrius: in 80,000 fours of random contacts, 60 searches, and 1,230 random worlds that the fuzzers move both ways, every second body in them upright ([note 016](../architecture/016-what-a-kernel-counts-on.md) says why). A processor without AVX2 comes to the same as well: the gate has one in qemu, and a Celeron with Windows was tried. In one strip, without rounds, ten scenes still have the bits of 0.1.0.
- **Negative** — `src/fours.cyr` is 1.1 MB of numbers for 73 kernels, 160 KB of machine code, by which a program with tawami grows. A kernel can't be debugged in Cyrius.
- **Negative** — A kernel knows where the fields of a record are. Whoever changes `TawamiSpring`, `TawamiBend`, `TawamiTwist`, `TawamiPatch`, `TawamiPair`, `TawamiHold`, `TawamiClose`, `TawamiLow` or `TawamiTile` changes `scripts/fours.py` as well ([note 016](../architecture/016-what-a-kernel-counts-on.md)).
- **Negative** — aarch64 gains nothing yet. The same script could write NEON for it, two numbers at a time.
- **Negative** — The rules of a seam stand in another order, and that costs a little: a cloth of 32 × 32 points that hangs by its edge is 1.70 mm from its exact place while it hasn't learned, and was 1.59. How much too long its threads are is the same, 17.0 parts in a thousand and 17.1. In wrinkles there is no difference to be seen.
- **Neutral** — For that reason, and because holds on bodies are sorted by bodies, worlds of more than one strip end at other last digits than before. Of 368 random scenes with contact 355 come to rest, as many as before.

## Alternatives considered

- **The compiler's verbs with rows of 16 or 32 rules.** Reckoned, not tried: twice as fast at best, as every intermediate result goes through memory.
- **Waiting for a compiler that keeps numbers in registers.** It would help every program, and this one still by less than four at a time. When it comes, kernels that no longer pay can go: the loops are there.
- **Fewer small steps where little happens.** It would change what comes out.
- **A graphics card.** Later, if somebody needs more.
