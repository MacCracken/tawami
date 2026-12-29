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

## Alternatives considered

- **Colors.** Too many places to wait.
- **Each thread with a copy of the points, averaged afterwards.** The result depends on the number of threads.
- **A graphics card.** Later, if somebody needs more.
