# 0030 — A solid touches with its surface, and its corners ride on the cubes

**Status**: Accepted
**Date**: 2026-12-29

## Context

A solid is a lattice of cubes ([ADR 0028](0028-cubes-not-tetrahedra.md)), and what it looks like is a surface of its own, whose corners lie anywhere between the points of the lattice. Bodies, cloths and other solids have to meet that surface. The points of the lattice won't do: where the surface cuts through a cube, some of them are in the air beside the shape.

Everything that touches so far is made of points, threads and faces ([ADR 0014](0014-contact-is-a-plane.md), [0015](0015-threads-and-faces-are-held.md), [0017](0017-cloth-on-cloth.md)), with a search, a guarantee, sleep, several threads and kernels. A second kind of contact beside all that would have to bring all of it again.

## Decision

**The surface of a solid is made of threads and faces like a cloth, its coat.** Its edges are no longer than one and a half cubes, so that what presses on the middle of a large face is felt there and not at its far corners. When the shape fills all of its cubes, as a box does, the coat is made of their sides. Else it is the shape's own surface, whose long edges are cut in halves.

**A corner of a coat that is no point of the lattice is a rider.** To whoever searches, looks or measures, it is a point like any other. It has no mass, and it is where its cube has it: at the same part of the way between eight points. A push on it is a push on these, for each by its part. What is felt there as a mass follows from that, and where several corners ride on the same points, it is added up over all of them, or a face would be pushed three
times as far as it should be. The points of a lattice that aren't corners touch nothing.

**Bodies and riders take turns until nothing moves any more**, before the cubes and after them, as riders of one cube aren't free of each other. Each small step begins with the forces that the last one ended with. Contacts of riders don't learn slowly, as those of points do ([note 018](../architecture/018-what-learns-slowly-drives.md)).

**While it settles, a solid loses its speed four times as fast as a cloth, and learns four times as fast.**

**The way between two parts has to lead out of both.** Where a point is nearest to a side or a corner of a face, the way between them leans. That is right at the rim of a thing. In the middle of a flat piece, what slides would be caught at each seam between two faces. So a contact counts only if nothing that is joined to the two places lies further along the way than they do. Else the face's own direction is taken, or another contact is the right one.

**Nothing passes through anything, by more than one direction.** [ADR 0017](0017-cloth-on-cloth.md) has one: the way at the beginning of the small step. When that doesn't separate two parts at its end, all other directions are tried, and then those for each half of the step, for a quarter, and down to a 32nd. All points go straight, so each part of the step can be judged like the whole. Only what none of these clears is pushed apart. This holds for cloth as well.

**What two rules can't agree on stays where it was.** If something is in a body because it was kept from passing through something else, or the other way round, and five turns don't help, it doesn't move in that small step.

**Parts of one solid that are less than a cube apart in its shape are no pairs.** The stuff between them keeps them apart.

## Consequences

- **Positive** — Everything that a cloth can do with a body or a cloth, a solid can do with either, and with another solid: rub, stick, rest, sleep, carry and be carried. A box touches by the same kernels.
- **Positive** — It is right where there is a formula. A block slides on a slope as Coulomb's law says to nine digits, a stone whose corners ride to six, and a block on another one to five. A tower of three blocks is as high as the law says within 1e-11 m, and each carries what is above it to 1e-12. A ball in a groove presses on both sides with its weight over 2·cos. A ball between two plates needs Hertz's force, within 2 % when what is pressed flat is three cubes wide from its middle to its rim, 4 %
  with two and 19 % with one.
- **Positive** — In 54 random worlds, in which soft and stiff solids are thrown at each other, at bodies and at cloths, a second program finds nothing that has passed through anything, in any small step. Nothing gets deeper into a body than 0.01 mm, nothing wins energy, and kernels and threads change no bit. `tests/bumps.fcyr` has 24 of them.
- **Positive** — The other ways help cloth too. Pairs of cloths are pushed apart less often without need.
- **Negative** — It takes time. The surface of a solid has many small pieces near each other, and the search has to look at all of them: with two balls of 300 cubes each on each other it is half of a frame. What a surface has more of corners than its cubes need costs more than it brings.
- **Negative** — Contacts with riders are done one after the other, by one thread and without a kernel, as each may move up to 32 points.
- **Negative** — When two solids hit each other hard, a tenth to a quarter of the spin gets lost with 40 small steps in a frame. Motion doesn't. What rubs acts at two places that are as far apart as things go in a small step, and pushing corners apart turns things.
- **Negative** — The legs of a U that are less than a cube apart can go through each other.
- **Negative** — Solids don't feel the air: their faces have it on one side only, and count as no plates.
- **Neutral** — Nobody may hold, move or push a rider (`TAWAMI_ERR_POINT`). Who goes through the points of a solid takes `tawami_solid_points` of them, from its first one on, and not all up to `tawami_points`.

## Alternatives considered

- **The points of the lattice, with a distance for each** to the surface. A round thing would touch like a staircase.
- **Corners with a small mass of their own, tied to the cubes by springs.** Whatever is light stops what is heavy only after many small steps, and until then it sinks in.
- **The surface as the shape has it.** A box has twelve faces. A ball that lies in the middle of one would be carried by its far corners, and wouldn't press a dent.
- **The surface cut along the sides of the cubes.** Every triangle falls into three or four pieces, some of them as thin as a hair, and it brings nothing: between its corners a surface is flat anyway.
- **A law of contact with a stiffness** (penalty). It lets things in, by as much as they are heavy.
- **Solving for the moment at which two parts meet**, as many do. The other ways and halves of a step need no equation of the third degree, and what they clear is clear for certain.
