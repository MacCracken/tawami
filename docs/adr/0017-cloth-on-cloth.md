# 0017 — One direction that separates two parts keeps them from passing

**Status**: Accepted
**Date**: 2026-12-28

## Context

A cloth on the stool went through itself in up to 582 places while it fell. Cloth on cloth is the hardest part of such a library ([plan](../development/plan.md)): both sides move, both are thin, and a mistake can't be mended. Once a thread is
on the wrong side, contact holds it there.

Contact by forces alone fails sooner or later, because one pass over many contacts doesn't satisfy all of them. The usual way out is to solve a cubic equation for the moment at which two parts meet, for each pair and each small step (Bridson, Fedkiw and Anderson, 2002).

## Decision

**Two kinds of pairs**: a point and a face, and two threads. What has a point in common is no pair.

**Contact is what it is with bodies** ([ADR 0014](0014-contact-is-a-plane.md), [ADR 0015](0015-threads-and-faces-are-held.md)): the way between the nearest places at the beginning of the small step, a force that only pushes, levers, rubbing, learning. Lewin (2018) has
the same plane for each step.

**A guarantee of its own, after contact.** If one direction separates two parts at the beginning of a small step and at its end, it does so all the time between, because all points go straight, and so each distance along that direction changes evenly. Nothing can have
passed then. So at the end of each small step, for each near pair, every point of the one part has to be before every point of the other, along the way between them at the beginning.
- Pairs that break this are pushed apart, by turns, up to 20 times. This keeps momentum, and it never pushes them further apart than they were.
- Since [ADR 0030](0030-a-solid-touches-with-its-surface.md) a pair that breaks this may be cleared by any other direction, also by one for each half of the step or a part of a half. So fewer pairs are pushed.
- If that isn't enough, their points stop on the way, before a plane in the middle. Any that are in the way of those stop as well. This always ends, because all of them could have stayed where they were.

**A side belongs to one face, and a corner too** (Curtis, Tamstorf and Manocha, 2008), so that what touches there touches once.

**They stay as far apart as both are thick.** Along one cloth, places that are s apart are never asked for more than 2·s/π, which is what a half circle leaves them. Otherwise a cloth with small meshes would push itself apart.

**What sticks remembers where it began to**, and forgets it within a third of a second ([note 010](../architecture/010-rubbing-needs-a-memory.md)).

**It is switched on**, with `tawami_each_other`, because it needs a number for rubbing and costs time.

## Consequences

- **Positive** — Nothing passes. In 30 random crowds of ropes and cloths, a second program solved for the moment of passing in each of 31,740 small steps:

  | Switched on | Small steps in which something passed |
  |---|---|
  | contact and guarantee | 0 |
  | contact alone | 28 |
  | guarantee alone | 0 |
  | neither | 393 |

- **Positive** — No cubic equation. The test for a pair is three or four differences.
- **Positive** — The laws hold: impacts to 1e-9 m/s, the lever to eight digits, slopes to ten. Three cloths of 2 mm lie 1, 3 and 5 mm above a floor, to 0.1 nm, and each carries exactly those above it.
- **Negative** — A fast pair that would just miss each other may be held up for one small step. (Hardly ever since [ADR 0030](0030-a-solid-touches-with-its-surface.md), in what keeps things from passing. The contact itself still does that at the rim of a cloth.)
- **Negative** — Points that had to stop on their way lose their speed against the world and not against each other. In the crowds above that happened 20 times.
- **Negative** — It costs time. The stool's cloth of 45 × 45 points takes three to six times as long, most of it for the search. That belongs to M3.
- **Negative** — What `tawami_move` does between two frames isn't looked at. To pull something along, it has to be moved a little for each frame.
- **Negative** — A cloth that goes through itself to begin with stays that way. Two that are sewn together by springs without a length push each other apart at the seam.
- **Neutral** — One number for rubbing in the whole world, until fabrics have their own (phase 3.2).

## Alternatives considered

- **Solving for the moment of passing.** It is in the tests, as the second program. Its rounding needs care, and it says only that something went wrong, not what to do.
- **A limit for how far each point may go**, half of the way to the nearest part (Chen and others, *Offset Geometric Contact*, 2025). It doesn't ask for a direction, so what falls while it is folded is held up, unless the search is repeated within the small step. A later talk by the same group (*Divide and Truncate*, 2026) has planes between the
  parts, as our last resort has.
- **Contact alone, with more passes.** Fewer mistakes, but none that can be excluded.
- **Always on.** Every world would pay, and there would have to be a number for rubbing that nobody chose.
