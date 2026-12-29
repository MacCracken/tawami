# 0022 — The last calculation works in packs, along the branches of a tree

**Status**: Accepted
**Date**: 2026-12-29

## Context

`tawami_rest` decomposes a large sparse system in every turn ([ADR 0013](0013-a-solver-of-its-own.md)), and for the stool's cloth of 45 × 45 points that was most of a minute or two. The old way went row by row through blocks of 3 × 3 numbers. It took one number after the other from all over the memory, on one core.

## Decision

**Points that have to do with the same later points are worked through together, as a pack.** A pack is a full table, column by column. What it leaves for later points goes to its parent, the pack that needs it next. This is the multifrontal method (Duff and Reid 1983, Liu 1992). Small packs join their parent when that adds hardly any zeros.

**Four numbers at a time**, with the compiler's verbs for rows of numbers: `f64v256_scale` and `f64v256_sub` where the processor has AVX2, and `f64v_scale` and `f64v_sub` elsewhere. **Not `f64v_axpy`, `f64v_fmadd` or `f64v_dot`**: they round once on aarch64 and twice on x86_64, or add in another order, and the bits would differ ([ADR 0004](0004-same-bits-and-a-stated-mistake.md)).

**Branches of the tree are tasks for the crew**, those with at most a 32nd of the work each. The packs that are left, near the root, are cut into tasks themselves: with n tasks each takes every n-th column, always the same ones, as they are still in its core. The order in which a number gets what is taken from it is that of the points, whoever does it.

**What surrounds the decomposition follows**: where each rule adds to the system is found once and not each time, and adding up the stiffness and the energy is shared by strips and seams ([ADR 0006](0006-strips-for-threads.md)). A new prop under a point or face joins only points that have to do with each other already. So the system is made anew only when cloth meets cloth.

## Consequences

- **Positive** — Adding up the stiffness of a cloth of 45 × 45 points and decomposing it takes 59 ms with one thread and 16 with eight, where it took 126. A cloth of 33 × 33 points in wrinkles comes to rest in 1.1 s with one thread and 0.36 with eight, where it took 2.6.
- **Positive** — The solution fits the system to a part of 1e-15, and what stops a decomposition is found at the same unknown.
- **Positive** — Of 128 random cloths and ropes on bodies the same number got to their place as before, 124.
- **Negative** — With contact it is still slow, and for another reason than the arithmetic: the stool's cloth of 45 × 45 points takes hundreds of turns, most of them for one or two faces that lie across the round rim of the seat, whose props hand their load to and fro ([note 012](../architecture/012-what-keeps-a-place-from-being-found.md)).
- **Neutral** — The second bundle needs `simd` from the standard library, for the question whether there is AVX2. `cyrius deps` brings it along.
- **Neutral** — `tawami_rest` ends at other last digits than in 0.1.0.

## Alternatives considered

- **Leaving the rows and only sharing them out.** What a row needs is spread over all that came before it, and threads would wait for each other thousands of times.
- **A loop of its own for the processor, in machine code.** Perhaps five times as fast again, but one for each processor, and each has to give the same bits. The verbs are the compiler's. (For the small steps, where rows are short, it was done after all: [ADR 0026](0026-four-at-a-time-in-machine-code.md).)
- **Columns side by side that fetch from all before them** (left-looking). It needs less memory, but then each column has to know its sources, and two threads can't work on two branches without asking each other.
