# 0011 — While a world settles, its springs learn what they have to hold

**Status**: Accepted
**Date**: 2026-12-28

## Context

With many small steps and one pass in each ([ADR 0003](0003-many-small-steps.md)), whatever hangs, hangs too low, and a finer cloth more so ([note 001](../architecture/001-finer-needs-more-steps.md)).
The cause: every small step begins without knowing how hard each spring pulled in the step before. The points fall, and one pass is too short to bring all of them
back. For a rope of n links the mistake is g·h²·n(n − 1)/2, whatever its stiffness, and no order of the springs makes it much smaller.

Physics engines for rigid things remember the forces of the last step ("warm starting"). Tried here, everything flew apart: a spring that remembers all of its last
force overshoots.

## Decision

**While a world settles, each spring learns its force slowly.** A small step begins with the force that the spring has learned. The pass then adds what is
missing, and a part of that is learned: `r·h` of it, r being the rate for each second. At rest nothing is missing any more, so nothing is wrong any more.

**r is half of the drag**, and the drag is 5 a second or more while a world settles. For a point on a spring this is x″ = −c·x′ − k·x − k·r·∫x, and Routh's rule says that it
comes to rest when r < c, and swings ever wider when r > c.

What has been learned stays when the world moves on, but nothing more is learned then: a moving world may have no drag at all.

## Consequences

- **Positive** — Tapes, chains and nets rest within 1e-10 m of their formulas and of Newton's method, with 5 small steps in a frame as well as with 20. A chain of rods that
  don't give way at all does too.
- **Positive** — It needs no system of equations, and it is a few lines.
- **Positive** — `tawami_unrest` tells whether it is there yet: a stiff net with 5 steps needs 45 seconds of settling, and one with 20 steps 15.
- **Negative** — A frame takes 1.7 times as long once a world has learned something.
- **Negative** — It helps what rests. What moves is as wrong as before, and note 001 still holds for it.
- **Negative** — It is slow where bending is stiff or the points are close, and a cloth with wrinkles never rests when the small steps are too long
  ([note 007](../architecture/007-wrinkles-need-short-steps-to-rest.md)). Both were found in phase 1.2.
- **Neutral** — [ADR 0010](0010-the-resting-place.md) wanted Newton's method for the same purpose. After phase 1.1 it looked as if learning could take its place. It can't, for the reasons just given.

## Alternatives considered

- **Remembering all of it.** Flew apart in ten of eleven trials, and was worse than nothing in the last. Remembering 99 % was hardly better.
- **Learning faster.** With r = 10 and a drag of 5, two of ten trials went wrong; with r = 2.5 none.
- **Two passes, there and back.** Better for soft springs, hardly for stiff ones, at twice the time.
- **Newton's method** at the end (ADR 0010). It comes as well, in phase 1.3.
