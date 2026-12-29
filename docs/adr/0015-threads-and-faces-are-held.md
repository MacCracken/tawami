# 0015 — Threads and faces are held where they come nearest

**Status**: Accepted
**Date**: 2026-12-28

## Context

With contact at the points alone ([ADR 0014](0014-contact-is-a-plane.md)), a cloth with meshes of 3.3 cm was 9 mm deep in the edge of a table and 13 mm in the corner of a box, and the edge of the stool showed through. Finer meshes make
that smaller, but never nothing, and cost a great deal ([note 001](../architecture/001-finer-needs-more-steps.md)).

## Decision

**Every thread and every face can touch a body between its points.** Ropes and cloths have all of theirs from the start; `tawami_thread` and `tawami_face` add others.

**It is held at its lowest place.** The distance to a convex body is a convex function, so a thread or a face has only one lowest place. On a thread it is where the slope of the distance goes through 0. In a face it is where the body
reaches furthest towards it. If it is one of the points, the point's own contact is enough.

**The points share the force as a lever does**, each by as much as the place is near to it.

**A hold lasts.** While it presses, it stays, even when the lowest place jumps, and then there is a second one. It moves along when the lowest place moves, and goes when another place is lower by two thousandths of a millimetre.

## Consequences

- **Positive** — The surface of a cloth stays out of a body, not only its points: at rest exactly, and in 319 random worlds with ropes and cloths by 0.03 mm at most while they move.
- **Positive** — A bar on a rail obeys the law of the lever to eight digits.
- **Positive** — What lies flat on a table costs next to nothing, as its lowest places are points.
- **Negative** — It took much care until things came to rest, and with 40 small steps in a frame or fewer, some cloths go on trembling by a tenth of a millimetre or two ([note 009](../architecture/009-what-makes-contact-tremble.md)).
- **Negative** — A frame takes 1.5 to 1.8 times as long for a cloth that lies on something.
- **Negative** — What moves more than about 3 cm in a small step may dip deeper into a body for a moment. Later counts found it at less speed as well: in 5 of 623 random worlds the middle of a thread of 5 to 9 cm, which moved some 5 mm in a small step over an edge or between two bodies, was 0.1 to 1.8 mm deep for some frames. Points never are.
- **Neutral** — Where a cloth lies over a ball, its faces touch and its points stand off a little, as with any body made of flat pieces.

## Alternatives considered

- **Finer meshes near edges.** The edge is somewhere else when the cloth slides.
- **More points in contact along a thread**, evenly spread. Many more tests, and an edge still finds the gap.
- **Rounding the edge of the seat** and a thicker cloth, to hide it. That is a picture and not an answer.
- **One hold for each thread**, always at the lowest place. A thread that lies flat over a rim is as low all along. Its lowest place jumped to and fro, and it never came to rest.
