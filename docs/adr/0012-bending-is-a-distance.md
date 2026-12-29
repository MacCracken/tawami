# 0012 — Bending is a distance

**Status**: Accepted
**Date**: 2026-12-28

## Context

Phase 1.2 needed rules that resist bending: along a rope, along both threads of a fabric, and against twist. The [roadmap](../development/roadmap.md) said "between neighbouring
triangles", which is what most programs do, after Bergou and others (2006). Two things spoke against it here ([note 005](../architecture/005-the-usual-rules-of-bending.md)):

- On a net of threads, that rule is 3 times too stiff along a thread and 4.5 or 9 times in between, so no single factor mends it.
- Rules made of sums of places, such as a − 2b + c, also resist when the points are pulled unevenly along the thread. There they work against the springs, and
  what they have learned ([ADR 0011](0011-springs-learn.md)) goes away far too slowly.

## Decision

**What resists bending is a spring that wants a distance to be 0.**

- **Along a rope or a thread**: how far the middle of three points is from the piece of line between its neighbours. For links of length l the spring has 4·E·I/l³ N/m.
- **Twist**: how far the two diagonals of a mesh pass each other by. For a mesh of x by y the spring has 8·√(B·C)/(x·y) N/m, B and C being the stiffness of the two threads.

Together a fabric then has the energy ½·(B·κx² + C·κz² + 2·√(B·C)·κxz²) for each square metre, which is a plate's when both threads are alike.

## Consequences

- **Positive** — The formulas hold: a clamped beam sinks as far as it should, with a mistake of 1/n² for n links; a plate is off by 0.8 % with ten links, lengthwise,
  across and turned; a twisted square by 0.1 %.
- **Positive** — Stretching and bending don't disturb each other: along a strip, settling is as quick as with springs alone.
- **Positive** — Contact needs the same two distances, point to piece and edge to edge.
- **Negative** — Bending itself settles slowly where it is stiff for a small step: note 001's strip by 2.3, 1.3 and 0.14 for each second with 10, 20 and 40 links. The last of these needs
  minutes. That is what the last calculation of [ADR 0010](0010-the-resting-place.md) is for.
- **Negative** — It wants a net of meshes with right angles. A cut of any shape, made of triangles, needs another rule. None is planned before clothes (7.3).
- **Negative** — A fold that is nearly shut is hardly pushed open, as sin² of half its angle is flat there. The thickness of the cloth keeps it open once there is contact (2.1).
- **Neutral** — A bend knows three numbers where a spring knows one, because it may point anywhere around the thread.

## Alternatives considered

- **Hinges between triangles**, as above: too stiff on a net. For triangles with equal sides they would do, with a factor.
- **a − 2b + c**: simple, and its slope never changes. Settling along the strip fell from 2.5 to 0.13 for each second with 20 links.
- **Angles**: right for sharp folds too, but they need an arc cosine, which costs many times as much when its bits are to be the same everywhere
  ([note 003](../architecture/003-same-bits-for-free.md)).
- **The distance to the whole line**: tried first, and wrong. A fold that is shut lies on the line again, so it counted as straight and stayed shut.
