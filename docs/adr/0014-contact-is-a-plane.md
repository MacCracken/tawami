# 0014 — A body stops a point at the plane between them

**Status**: Accepted
**Date**: 2026-12-28

## Context

Phase 1.4 needed contact between points and simple bodies. The first trial had taught what must not happen ([note 002](../architecture/002-contact-adds-no-speed.md)): it looked where a point was *after* a small step, and pushed it out of the seat, to
the nearest side. That fails for whatever is fast or thin. A point that goes 2 cm in a small step through a plate of 3 cm is nearest to its lower side, and one that goes further isn't noticed at all.

## Decision

**The place *before* the small step decides.** There the point was outside, and the body lies behind the plane that touches it at the nearest place. The point may not cross that plane in this small step. All bodies are convex
(floor, ball, box, disc, capsule), so whatever stays before the plane is outside.

**The force is what this takes, and it only pushes.** It acts within the small step, so nothing bounces.

**Rubbing is Coulomb's law with that force**: it takes away what the point moved sideways, up to `rub` times the pressure. One number for a body, and none for the cloth; the same for sticking and for sliding.

**Contact learns like the springs** while a world settles ([ADR 0011](0011-springs-learn.md)). So what lies on something rests as exactly as what hangs.

**At two bodies the two take turns** until nothing changes. If that doesn't end within 40 turns, the point stops on its way, before it crosses.

**A point that is inside to begin with** comes out at 10 cm a second. This counts neither as speed nor as pressure.

## Consequences

- **Positive** — What is outside stays outside, however fast it is and however thin the body. A point at 3 km/s stops on a plate of half a millimetre.
- **Positive** — The laws of sliding hold as they stand in books: slopes and grooves to ten digits, a rope around a bar to 3e-5, and what is held doesn't creep.
- **Positive** — It adds no energy, with rubbing or without.
- **Negative** — A fast point that would just miss an edge may be stopped by the plane for one small step. The mistake is about as large as its way in that step.
- **Negative** — Only points are stopped by it. For what lies between them there is [ADR 0015](0015-threads-and-faces-are-held.md), since phase 1.5.
- **Negative** — Every point is compared with every body. For many bodies a search will be needed (M3).
- **Neutral** — Bodies stand still. Bodies that move and are pushed back belong to M7. (Since 0.7.0 they are there: [ADR 0041](0041-a-body-sees-who-goes-along.md). All of this holds for them as well.)

## Alternatives considered

- **Pushing out what is inside**, as in the trial: see above.
- **A soft body** that pushes harder the deeper a point is. Then everything lies a little too deep, and stiffness is one more number that nobody can measure.
- **Two numbers for rubbing**, one for what sticks and one for what slides. It can be added when somebody has a source for both.
