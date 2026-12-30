# 0034 — A solid tears between its cubes, and its surface is cut open with it

**Status**: Accepted
**Date**: 2026-12-29

## Context

Rubber, jelly, cheese and clay break. For cloth the law is settled ([ADR 0033](0033-a-tear-goes-by-energy.md)): what is whole parts by strength, and a tear goes on by energy. A solid adds two questions. Where can it part, when it is made of cubes ([ADR 0028](0028-cubes-not-tetrahedra.md))? And what is there to see and to touch afterwards? The inside of a solid has no surface until something lays it open.

A third one came up on the way. The two sides of a new tear lie in each other's face. No rule for contact likes that, because contact goes by which side of a thing another one is on.

## Decision

**A solid that can tear** (`tawami_solid_tears`, `src/rift.cyr`) **parts along the sides of its cubes.** A point of the lattice becomes two, and each of its up to eight cubes goes with one of them. Cubes are never thrown away or cut, so nothing goes lost: no mass, no motion, no volume.

**It takes two numbers**: the strength, a true stress in Pa, and what a square metre of tearing takes, in J/m². The whole solid parts by the first, where the mean of the cubes around a point is pulled that hard. A tear goes on by the second. What the solid would give away is the force on a point of the material (Eshelby 1951), a sum over the cubes around the end of the tear, as it is for cloth. One ring of cubes sees 0.83 to 0.92 of what is really given away, so the sum is divided by 0.875. As in cloth, a tie between the two halves takes up just that energy.

**Both are judged by where a cube's points are right after it has done its part** in a small step, and not at its end. By then its neighbours have moved them again. In rubber, which hardly gives way to pressure, that made the stress wrong by 40 % with 40 small steps. So a cube notes its points when a tear ends beside it, and when it is pulled by more than half of what it bears.

**The surface is cut along the lattice beforehand** (`src/rind.cyr`): the triangles of the shape, and for each side between two cubes the shape's section there. When two cubes part, both show their copy of that section. So the surface is closed at any time, whatever has torn, with the shape's own volume in it (but see below). Corners keep their numbers and new ones come at the end. Each knows where it was in the shape, for textures.

**What has just parted stays kin until there is a gap.** As long as a cube and its former neighbour touch, they are no pair for the search. A fence takes its place: each corner may not go past the one that it was together with, and both open a gap of 0.15 mm, slowly and without a speed. From then on they meet as strangers.

**What can't be told apart goes on together.** Where contacts work against each other, as among crumbs, all their points go as far as they all come in the mean, for this one small step (`src/clump.cyr`, after the impact zones of Provot 1997 and Bridson 2002). Before that, such points stopped dead in mid-air. This holds for cloth and whole solids as well.

**A torn solid doesn't stop as a whole any more.** Only those points of its lattice do that carry what has to stop. Else one stuck corner would halt all pieces.

`tawami_solid_cut` parts whatever a triangular blade goes through, by the middles of the cubes. `tawami_rind_corners`, `tawami_rind_triangles`, `tawami_rind_places`, `tawami_rind_homes` and `tawami_rind_faces` say what there is to draw, and `tawami_rind_to_katachi` makes a part of a model from it, with a material of its own for what was within.

## Consequences

- **Positive** — The strip of Rivlin and Thomas begins to tear at 96.9 and 96.4 J/m² where 100 were asked for, one and two cubes thick (`tests/rend.tcyr`). Longer ones in trials did at 99.97 and 102.5.
- **Positive** — A sheet with a slit in its middle goes on tearing when it is 5 % and 4 % longer than linear fracture mechanics says, for two lengths of the slit (Feddersen's formula, `tests/slit.tcyr`).
- **Positive** — A bar without a flaw parts at 1.397 times its length where rubber's law with that strength says 1.390, and at 1.347 for 1.344 with a Poisson's ratio of 0. It is led in steps of 0.004.
- **Positive** — What is cut off falls as anything does. Half a block slides on the other half as Coulomb says, within 1.4 %, and stays when it rubs enough. A box that breaks on the floor is asleep, all pieces, after 3 s (`tests/shards.tcyr`).
- **Positive** — In a thousand random worlds with solids that break nothing passed through anything, no energy was won, motion stayed, and threads and kernels changed no bit. 30 of them are in `tests/rift.fcyr`.
- **Negative** — **A tear goes along the cubes.** A slanting one has steps, and pieces have flat sides and right angles.
- **Negative** — **What bends needs two cubes across it.** In the trouser test the pull is 1.4 times what it should be when the legs are one cube thick, and 1.05 to 1.12 with two. With three the tear wanders to the side, as it does with real rubber that has no groove.
- **Negative** — **With few small steps a tear begins late**, as such a solid is softer than it should be ([note 017](../architecture/017-few-steps-make-a-solid-soft.md)): at 115 J/m² for 100 with 40 small steps in a frame, and at 98 with 120, for cubes of 1 cm and 100 kPa.
- **Negative** — **Many pieces cost a lot.** A block of 125 cubes that breaks on a bar takes 57 ms for a frame in the mean, as all pieces touch each other. One of 1,000 cubes in five hundred pieces takes seconds.
- **Negative** — A solid that could tear takes 1.5 times as long as one that can't.
- **Negative** — In 62 of 304 random shapes the cut surface had tiny gaps, in cubes that the shape only just touches. No cube's pieces were off by more than a hundred-thousandth of its volume.
- **Negative** — It has to be said right after `tawami_solid`, before anything else is added, as its surface is made anew.
- **Neutral** — A solid that yields (`tawami_solid_yields`) can tear, too. What its cubes have flowed isn't counted as energy given away.

## Alternatives considered

- **Tetrahedra that are cut where the tear runs**, as O'Brien and Hodgins do (1999). The tear goes where it likes. But cut tetrahedra get thin, and thin ones need smaller steps without end. It would also be a second kind of solid beside the cubes.
- **To take away what is overstretched.** Simple and quick. But stuff goes lost, and how hard it is to tear goes by the size of the cubes.
- **A surface that is made anew from the cubes after each tear**, by marching through them. It needs no sections beforehand. But then the shape's own triangles and textures are lost, and a box gets round edges.
- **To let the two sides of a tear touch from the start.** They lie in one plane then, and which side one of them is on is a matter of rounding. Crumbs got stuck in each other by the hundreds.
- **To push pairs apart until none is left.** Among crumbs that doesn't end: two pairs that push a corner to and fro gain 4 % in a round.
