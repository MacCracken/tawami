# 0006 — Strips and seams for threads

**Status**: Accepted
**Date**: 2026-12-28

## Context

Two threads must not move the same point at once. The usual way is to give springs colors, so that those of one color share no point, and to do one color after
the other. A cloth needs a dozen colors, so the threads would wait for each other a dozen times in each small step, hundreds of times in a frame.

## Decision

The cloth is cut into strips of neighbouring rows, always the same ones. First all strips are done at once, each from its first spring to its last. Then all
seams between two strips are done at once. The threads wait twice in each small step.

## Consequences

- **Positive** — The result has the same bits for any number of threads, because the order inside a strip and a seam never changes.
- **Positive** — 7.3 times as fast with eight threads, measured (P1).
- **Negative** — A thread that loses its core holds up all others. On a machine with other work, fewer threads are faster.
- **Neutral** — Cloth that is no rectangle, and solids, need a way to cut them into such pieces. That is M3's work.

**How it came out** (phase 3.1, 2026-12-29). There is one way for every mesh (`src/plan.cyr`). All points stand in a row, and it is known for each place how far the rules reach over it. A cut may be made where none reaches over two cuts, and where no point is reached by two seams. The row is the numbering, which is the best
there is for a cloth, or else the levels from a point at the edge ([ADR 0013](0013-a-solver-of-its-own.md) has them, too), whichever leaves less to wait for. The longest strip and the longest seam together, as a part of all the work: 0.129 for 32 × 32 points, so eight threads can be 7.8 times as fast; 0.16 and 0.18 for 10 × 100 and 100 × 10; 0.17 for a net of
40 × 40 that is numbered at random. Springs go before bends and twists, as before, so the threads wait four times in a small step and not twice. What is smaller than some 190 points of a cloth stays in one strip, and there the order is the old one. Contacts can't be cut that way ([ADR 0020](0020-contacts-in-rounds.md)).

## Alternatives considered

- **Colors.** Too many places to wait.
- **Each thread with a copy of the points, averaged afterwards.** The result depends on the number of threads.
- **A graphics card.** Later, if somebody needs more.
