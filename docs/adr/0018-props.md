# 0018 — What holds a cloth up is a prop, which learns its force

**Status**: Accepted
**Date**: 2026-12-28

## Context

[ADR 0010](0010-the-resting-place.md) wanted the exact resting place also for what lies on something, or on itself. Newton's method goes down an energy, and contact has none: it pushes, but never pulls; it is there or it isn't; and
how hard it may rub depends on how hard it is pressed. Which places touch changes while the resting place is being found.

## Decision

**Each place that touches is a prop**: for Newton's method a stiff spring that pushes and never pulls, and that holds sideways up to a limit. That has an energy, so [ADR 0013](0013-a-solver-of-its-own.md)'s solver and the rest of
phase 1.3 stay as they are.

**A prop knows a force, and learns.** When all is in balance, each takes over the force it had, looks where it is and which way is out, and the calculation goes on. In the end it carries its load without being pressed in at all.
This is the method of multipliers (Hestenes 1969, Powell 1969), with rubbing as Simo and Laursen have it (1992).

**A step is planned with what it will meet.** Before a step counts, everything is looked for that would touch at its end. That gets a prop, seen from where the step starts, and the step is planned again.

Six rules came from watching it fail ([note 012](../architecture/012-what-keeps-a-place-from-being-found.md)):
- What sticks, sticks at a place of the cloth. If another place gets lower, that gets a prop of its own.
- What slides holds a tenth less than what sticks, for one round.
- Props of the same thread or face that come to the same place become one.
- Less than a nanometre counts as nothing.
- When three rounds in a row have made nothing better, the props become ten times as stiff, or as soft as before again.
- No step is longer than half a millimetre, and none goes through anything.

**The world never comes out worse than it went in.** If the largest force has not become smaller, everything is put back as it was.

## Consequences

- **Positive** — Measured on 2026-12-28, all with cloths that touch themselves. Force left on a point, in newtons, before and after:

  | Case | Before | After | Time |
  |---|---|---|---|
  | A cloth of 12 × 12 meshes on a round table | 4.6e-4 | 8e-11 | 0.6 s |
  | The same of 20 × 20 meshes | 3.7e-3 | 4e-11 | 6 s |
  | A heap of 8 × 8 meshes | 6.5e-3 | 4e-11 | 1.8 s |
  | The stool's cloth, 22 × 22 meshes | 1.6e-2 | 7e-11 | 4 to 8 s |
  | The stool's cloth, 44 × 44 meshes | 7.8e-3 | 7e-11 | one to two minutes |

- **Positive** — A judge that shares only the places with the library (`tests/judge.cyr`) finds the same: forces to 1e-10 N by the second calculation, every contact within a nanometre of its distance by its own measure, none that pulls, and none that holds
  more than its rubbing allows. A strip that sticks out over a table agrees with the formula for a beam, to 1.0, 0.27 and 0.07 % with 40, 80 and 160 links.
- **Negative** — It is not always found. Of 136 random cloths and ropes that had settled on a body for two seconds, 132 got there. The others say how much is left, and stay as they were or come nearer.
- **Negative** — It takes time: a decomposition for each turn, and a few hundred turns where much touches. For a model that is once.
- **Negative** — It finds *a* resting place. Where rubbing holds, there are many.
- **Neutral** — `tawami_unrest` now knows that at a sharp edge a point without a thickness can be pushed out by either side.

## Alternatives considered

- **A stiff spring without a memory.** What it carries presses it in, and what it may carry at all depends on its stiffness.
- **Which places touch as a question of its own**, answered by switching them on and off between exact solutions (active sets). With hundreds of places that stand almost in the same spot, such as a face, its sides and its corners at a round rim, their equations contradict each other or say the same thing
  twice.
- **One prop for places that are close together.** Tried. It took longer, and fewer cloths got there.
- **Learning whenever something has moved far**, but only where it is and not the force. Tried. Old props stayed pressed and new ones came, up to 1,400 for 56 points.
- **Joining all props that are near each other**, within a third of a percent of a face. It shifts their load by up to 60 micrometres, and that sets off the next slide: a cloth of 20 × 20 meshes on a table no longer got there.
