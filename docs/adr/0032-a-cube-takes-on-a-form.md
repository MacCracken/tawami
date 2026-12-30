# 0032 — A cube that can't take more takes on another form

**Status**: Accepted
**Date**: 2026-12-29

## Context

Clay, wax, dough and soft metals keep a dent. The cubes of a solid always want to be cubes again ([ADR 0029](0029-rubbers-law-cube-by-cube.md)). For a sheet the question of what is too much had to be asked of the forces ([ADR 0031](0031-a-sheet-remembers-its-bends.md)). That was tried here first, and it blew up: in a hard blow, a force that is cut off no longer keeps a cube from being turned inside out.

## Decision

**Each cube of a solid that yields has a form of its own**, and its law goes by how it is deformed against that (`tawami_solid_yields`, `src/dent.cyr`). A solid that nobody asks to yield is worked through as before.

**At the beginning of each small step the form follows.** Every such cube looks at where its points are. When its stress there is over the limit, by the rule of von Mises for the area as it is now, its form goes along just until it isn't any more. The volume of the form stays. As no point moves by that, it only ever takes energy away.

**Within the small step nothing is cut off.** The cube is springy against its form, however hard it is hit.

**The ways to buckle give way too**, as they carry what bends within one cube. The nearer the cube as a whole is to its limit, the less is left for them, by the path that one half of a bent section takes. They rest at most a tenth of a side from straight. A bar bent around twice its own thickness needs no more, and beyond it corners would change places.

**A form goes only so far**: to some 1.8 times as long as it was, or half as high. After that the cube is springy, as if it never yielded. A lattice goes along with its stuff, and cubes as flat as cards push their neighbours about.

**No point of a lattice weighs less than a fiftieth of one within the solid.** What it gets is taken from the others, so that the weight and its middle stay the shape's own. This holds for all solids, also those that never yield.

## Consequences

- **Positive** — A cube between a smooth floor and a weight that grows to three times its limit is as high as the law says within 4 in 10,000, under the weight and without it, and its volume stays.
- **Positive** — A bar that is bent and let go keeps what a section of fibres keeps: within 1 % with four cubes across, whether it was bent to twice the bend of the first yield or to four times. With two cubes it is 1 % too little at four times, and 15 % at twice.
- **Positive** — It holds still. Of 1,000 lumps of clay that hit a floor with 3 to 8 m/s none blew up. In 40 random worlds no energy is won, motion stays the same, and threads and kernels change no bit (`tests/clay.fcyr`).
- **Positive** — Springy solids are safer as well. In 0.3.0 one or two of 1,000 lumps that hit a floor that hard blew up for a moment, at corners that weighed half a milligram beside others of ten grams. Now none of 2,000 does.
- **Negative** — Solids whose surface cuts through cubes move by other digits than in 0.3.0, as some of their weight has moved. The mixed products of their weights, which tell how they turn about a slanted axis, are off by up to 0.6 %. Boxes are as they were.
- **Positive** — What rests is at rest. Of 48 random lumps on a floor the middle one has 2e-13 of its weight left as a force that nothing holds, and the worst 3e-5. In 0.3.0 it was 6e-4, and 4e-3.
- **Negative** — Cubes that yield take longer than those that don't, though they have kernels too: a lump of 300 cubes on a floor 6.1 ms for a frame of 20 small steps with one thread, in place of 2.9, and 14 in the frames in which it hits. Four cubes of which one gives way are left to the loop in Cyrius. Without kernels it takes five times as long.
- **Negative** — It asks places, so these have to be right: with fewer small steps than `tawami_steps_wanted` says, it flows too much. A cube flowed 0.9 % past its limit with 40 steps in a frame while its load grew in three seconds, and 0.05 % with 160. For blocks of real metal no number of steps is enough, as for all solids.
- **Negative** — What should become a flat cake becomes a lump of half the height, and springs a little.
- **Neutral** — `tawami_solid_flowed` says how much a solid has flowed. That is the number by which a game could tell a scratch from a wreck.

## Alternatives considered

- **Cutting the force off at the limit**, within the small step. It is exact for things that are pressed slowly, and was built first. A small block that was shaken at 5 m/s in empty space won energy without end.
- **Letting nearly empty cubes share the form of a full neighbour.** When the neighbour flows, they get a form that their own points know nothing of, and that adds energy.
- **Letting them follow what the neighbour does.** They would have to look at points that another thread may be moving just then.
- **A new lattice when the old one is too flat**, as people do who press metal. It is what a flat cake needs. If somebody wants one, it can come after 1.0.
- **Grains instead of cubes** ([ADR 0009](0009-grains-stay-in-pravash.md)), which have no form to lose. pravash has these, for snow and sand.
