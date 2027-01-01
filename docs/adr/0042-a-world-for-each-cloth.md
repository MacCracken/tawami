# 0042 — In kiran each cloth has a world of its own, and impetus goes first

**Status**: Accepted (the maintainer decided on the names, where a cloth is, that two don't touch, and that they are heard, 2026-12-31)
**Date**: 2026-12-31

## Context

kiran 2.0.0 has entities that come and go, bodies of impetus, levels as text, a renderer and sound. Cloth has to fit into that as water and wings do: an entity has it, and it acts by itself. A world of tawami can hold many cloths, but points can't be taken out of it again. And a cloth and a body push each other in both directions, while each is moved by another library.

## Decision

**`KiranCloth` and `KiranRope` are components, and each has a world of tawami's of its own.** The words in levels are `cloth` and `rope`. Two cloths don't touch each other.

**A cloth hangs in the plane of x and y of its entity, with its middle there**, as kiran's simple shapes do. What is held goes along with the entity. When that jumps by more than two metres in a step, the cloth is made anew.

**In each step impetus goes first, and then tawami**, which leads the bodies that are near from where they were to where impetus has them ([ADR 0041](0041-a-body-sees-who-goes-along.md)). What the cloth does to them beyond what was expected counts at once, in their speed and in where they are. What was expected is the smaller one of what the cloth did in the last two steps: impetus has pushed the body with that already, together with its weight and the floor. So a ball is stopped in time, and a crate under a tarp rests.

**A body that stands firmly is left alone**: when it hardly moves, something else carries it, and the cloth can neither lift it, nor push it aside or tip it over by what 0.2 of rubbing would hold.

**What a cloth hangs on it doesn't touch.** A flag goes through its pole.

**No cloth is quite flat.** Its points begin up to a hundredth of a mesh before or behind its plane, the same ones each time. Without that a flag in still air stands out from its pole like a board.

**It is made here, and goes to kiran** ([request](../development/kiran-cloth.md)). Until then it is in [`engine/`](../../engine/), a small project that takes kiran's released bundles as a game does.

## Consequences

- **Positive** — A flag, a curtain, a tarp, a washing line, a net that catches a ball and a cape on a figure are an entity and a few numbers each.
- **Positive** — What hangs still sleeps and costs next to nothing, whatever moves elsewhere. Who is gone is gone with all its memory.
- **Positive** — It has the same bits on every target, as kiran and impetus have them as well.
- **Negative** — Two curtains can go through each other where they overlap.
- **Negative** — A rope is held by bodies, and doesn't pull at them: a lamp can't hang on one yet.
- **Negative** — impetus lets a crate that was nudged rock for ever. Cloth on one that hasn't come to rest before trembles with it. Filed there.
- **Negative** — Bodies in two dimensions aren't met.
- **Neutral** — A hull and a line are met as the box around them, as water does it.

## Alternatives considered

- **One world for all cloths.** Then they would touch. It costs twice the time where they do, the cloth that wants the most small steps would set them for all, and taking one out needs new work here.
- **tawami first, and impetus with what came of it.** The cloth would know of a floor or a wall only one step later, and press a crate into the ground each time.
- **All that the cloth did in the last step as what is expected.** A ball that has just been hit would be pushed once more, and back again.
- **The entity at the side that is held.** Where a cloth is would change with what is held.
