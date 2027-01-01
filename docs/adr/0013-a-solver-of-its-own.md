# 0013 — The last calculation has a solver of its own

**Status**: Accepted
**Date**: 2026-12-28

## Context

The last calculation ([ADR 0010](0010-the-resting-place.md)) solves a system of equations in every turn: three for each point, up to ten thousand and more, in which each point has to do with a
dozen others. The [plan](../development/plan.md) counted on hisab for it. hisab 3.6.0 has two solvers for such systems, GMRES and BiCGSTAB, and both creep up to the answer. A cloth is hard for that: its threads
are about 100,000 times as stiff as its bending. BiCGSTAB on the systems at rest, asked for 8 digits, with the 3 × 3 blocks of the points divided out first:

| Case | Unknowns | Stiffest over softest | Rounds |
|---|---|---|---|
| Strip of 40 links | 120 | 6e7 | none of 720 was enough |
| Cloth of 13 × 13 points | 501 | 4e5 | 874 |
| Cloth of 23 × 23 points | 1,581 | 2e6 | 4,407 |

It also can't say whether the energy rises in every direction, and that is the difference between a hollow and a ridge.

## Decision

**A direct solver in tawami**: Cholesky's decomposition for sparse systems, row by row, with 3 × 3 blocks (`src/factor.cyr`, after Davis, 2006). It ends in a fixed number of steps, says at which unknown
the energy stops rising, and shows a direction in which it falls.

**The order of the points decides how much work it is.** The multiplications for one decomposition, in millions:

| Cloth | As numbered | Cuthill and McKee | Least degree | Dissection by levels |
|---|---|---|---|---|
| 33 × 33 | 60 | 40 | 30 | 30 |
| 61 × 61 | 740 | 390 | 290 | 190 |
| 101 × 101 | 5,590 | 2,900 | 1,700 | 950 |

Dissection by levels (George and Liu, 1978; `src/order.cyr`) is the best of them, and asks only who is joined to whom. So it does for ropes, seams and, later, for points that touch.

## Consequences

- **Positive** — The last calculation needs no other library. The second bundle does since 0.4.0, for models ([ADR 0016](0016-a-cloth-in-a-model.md)).
- **Positive** — Exact to rounding: 1e-13 N is left on a cloth of 1.2 N.
- **Negative** — 450 lines that a library for mathematics would be the right place for. If hisab wants them, tawami can use them from there ([plan](../development/plan.md), S6).
- **Negative** — A decomposition grows faster than the cloth: 33 ms for 33 × 33 points, 0.23 s for 61 × 61, 1.4 s for 101 × 101. A cloth in wrinkles
  takes 20 to 130 of them, and more if it has hardly settled.

## Alternatives considered

- **hisab's solvers**, as above.
- **Conjugate gradients** needed 411, 565 and 1,355 rounds for the same three. Better, but it grows with the cloth, and hisab doesn't have it for such systems.
- **A full system**, as in the tests: for 61 × 61 points a gigabyte.
