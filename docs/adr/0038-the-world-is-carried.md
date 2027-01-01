# 0038 — The world is carried along with a figure

**Status**: Accepted
**Date**: 2026-12-30

## Context

A head of hair has to go where a figure goes. But bodies stand still in this library ([ADR 0014](0014-contact-is-a-plane.md)): the head, the neck and the shoulders that the hair lies on. The roots of the hair can be led, the bodies can't.

Bodies that move are planned for the engine (0.7.0), where a ball is thrown at a flag. They touch every rule of contact: of points, of threads and faces, of solids, of what has dipped in, and of what sleeps.

## Decision

**A world can be carried** (`tawami_carry`): whoever makes it says before each frame where its origin will be and how it will be turned, seen from outside. Bodies and held points stay where they are in the world. Everything else feels how it speeds up, brakes and turns.

**It is worked out by speeds, and not by forces.** At the beginning of each small step the speeds are turned into those that somebody outside sees, along the axes of the world as it stands. With these the air, the drag and all rules that give a speed do their work. Just before the points fall they are turned back, for the world as it stands at the end of the small step. Both are one matrix for a place and one for a speed, the same for all points.

**Gravity, wind and drag are told as they are outside.**

**One world for each figure.** What a figure wears and what hangs on it is in it, with the few bodies that it is made of.

`tawami_jump` puts a world somewhere else, and nobody in it feels it. For hair in a world at rest there are `tawami_hair_lead` and `tawami_hair_jump`.

## Consequences

- **Positive** — **It is exact.** A rope, a cloth and curls of hair in a world that is carried about by a metre and turned by 2 radians in 0.6 s, and the same things in a world at rest where all that is held is led alike: for somebody outside their places differ by 0.04 µm. What flies freely through a layered wind differs by 10⁻¹² m.
- **Positive** — Nothing else had to change. Contact, rubbing, sleep and tearing work in it as they do at rest, for cloth, ropes, solids and sand as well.
- **Positive** — It costs little: 300 strands took 0.86 ms with eight threads when their head walks in the wind, and 0.74 when it stands where there is none (phase 8.3).
- **Positive** — A figure can be thousands of kilometres from the origin of its scene, and its hair still has its own small numbers.
- **Negative** — Two figures with a world each don't touch each other.
- **Negative** — Bodies that move against each other, an arm that brushes through hair, wait for 0.7.0 (they are there since: [ADR 0041](0041-a-body-sees-who-goes-along.md)). A head may turn on its neck, as it is round.
- **Neutral** — As with a point that is led, the speed changes from frame to frame and not within one.

## Alternatives considered

- **Bodies that move, now.** They are needed later. For hair they would bring the same as this, for much more, and with new ways to go wrong.
- **Forces of inertia**: of speeding up, of turning, and the two that act on what moves in something that turns. The textbook's way. They are only right in the limit of small steps, and hair on a head that nods could slowly win or lose energy by it.
- **To lead the hair through a world at rest, and move the bodies' places by hand.** What lies on them would be pushed out of them slowly, or be left inside.
