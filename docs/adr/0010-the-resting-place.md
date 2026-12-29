# 0010 — A last calculation finds the resting place

**Status**: Accepted; done without contact since phase 1.3 (`tawami_rest`), and with it since phase 2.2 ([ADR 0018](0018-props.md))
**Date**: 2026-12-28

## Context

The probes of M0 compared cloth at rest with a second calculation. A fine cloth with 20 small steps in a frame was up to a centimetre off, and even hundreds of
steps leave a mistake ([note 001](../architecture/001-finer-needs-more-steps.md)). The second calculation left a force of 1e-13 N. The first use is a model
([ADR 0008](0008-the-stool-first.md)): only the resting place counts there, and time hardly does.

## Decision

The small steps bring a cloth to rest. Then, when it is asked for, a last calculation moves it to the place where no force is left: Newton's method on the energy
of springs, bending and height. It is part of `tawami-model`, the second bundle.

**With contact, "no force is left" means something weaker.** A point that touches may not go deeper, and rubbing holds a cloth in many places, not in one: a
tablecloth pushed a millimetre aside stays there. So the result is *a* resting place, next to the one that the steps found, where every force that is left is held by
the seat or by rubbing. The largest force that isn't is reported.

## Consequences

- **Positive** — For a cloth without contact, the mistake is far below a micrometre, whatever the number of steps.
- **Positive** — The number of steps of a model can be chosen for its folds, not for its accuracy.
- **Negative** — Two more phases in 0.1.0, the second of them hard: which points touch changes while the place is being found.
- **Negative** — A cloth can rest in more than one set of folds. The calculation has to stay near where it began, and gives up with an error if it can't.
- **Neutral** — It removes the solver's mistake and no other. How far apart the points are, and how good the fabric's numbers are, still count.
- **Neutral** — A cloth in motion gets nothing from it.

## What came of it

- It takes the exact stiffness, and adds a part of the masses to it where the energy falls away in some direction. Two other ways were tried on the same cloths. They found the same places,
  and neither was quicker on the hard ones.
- **It ends in a hollow, not on a ridge.** A strip that stands upright stays up to the height that Greenhill found in 1881, and leans over beyond it. A cloth that lies in one plane, too wide for its hooks, leaves the plane.
- [ADR 0011](0011-springs-learn.md) reaches the same place for much of what hangs. What only this reaches: strips with points a millimetre apart, very stiff ones, and cloths in wrinkles
  ([note 007](../architecture/007-wrinkles-need-short-steps-to-rest.md)).
- It has a solver of its own ([ADR 0013](0013-a-solver-of-its-own.md)), so the second bundle doesn't need hisab for it.
- **With contact** it finds a place next to the one that the steps had found, with a ten-billionth of a newton left, for most cloths and not for all ([ADR 0018](0018-props.md)). Where it doesn't, there is no error: it says how much is left, and the world is no worse than before.
- Afterwards every spring knows what it has to hold, so the world stays where it is when it moves on, if the small steps are short enough for its wrinkles.

## Alternatives considered

- **More steps.** For points 2 mm apart, 1,280 small steps in each frame still left 0.01 mm.
- **Only in the tests.** Then we would know the right place and not give it to anybody.
- **In the first bundle.** Every game would compile a solver for systems of equations that it never calls.
