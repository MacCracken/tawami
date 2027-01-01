# tawami — Roadmap

> The order of work up to 1.0.0. Each phase is one step: it ends with its tests, documents and a CHANGELOG entry, and the gate passes. The
> [plan](plan.md) has the reasons and the measurements; [`state.md`](state.md) says where it stands.

**The goal**: a cloth, a rope or a block of rubber moves as the real one does, with a mistake that is known, in a model as well as in a game. The kiran port
kept priority over all of this until 2026-12-31, when kiran 2.0.0 was released.

| Release | Theme | Milestone | State |
|---|---|---|---|
| — | Preparation | M0 | done 2026-12-28 |
| **0.1.0** | A cloth that is right | M1 and M2 | released 2026-12-29 |
| **0.2.0** | Real fabrics, in real time | M3 | released 2026-12-29 |
| **0.3.0** | Soft solids | M4 | released 2026-12-29 |
| **0.4.0** | Dents and tears | M5 | released 2026-12-30 |
| **0.5.0** | Grains and snow | M6 | released 2026-12-30 |
| **0.6.0** | Hair | M8 | released 2026-12-30 |
| **0.7.0** | In the engine | M7 | released 2026-12-31 |
| **0.8.0** | Hardening | M9 | next |
| **0.9.0** | Freeze | M10 | |
| **1.0.0** | Stable | | |

## 0.1.0 — A cloth that is right ✅

*Done when* katachi's stool wears a cloth that doesn't pass through the seat or itself, and the tape, a hanging chain and a strip that bends rest where they
should, within the stated mistakes.

- [x] **M0 Preparation** — repository, decisions, probes
- [x] **1.1 Points, rules, small steps** (2026-12-28). The tape and the hanging chain against their formulas, and nets against the second calculation (Newton's
      method), which is part of the tests. The gate on three targets came with it. Beyond the plan: springs learn what they have to hold, so that what rests hangs
      right ([ADR 0011](../adr/0011-springs-learn.md)).
- [x] **1.2 Bending** (2026-12-28), along ropes and threads and against twist, and whole cloths of a fabric. Not between triangles as planned, but as distances
      ([ADR 0012](../adr/0012-bending-is-a-distance.md)). The strip of note 001 at three distances of points, a plate, a twisted square and a hanging cloth against formulas and the second calculation.
      `tawami_steps_wanted` says how many small steps it takes.
- [x] **1.3 The resting place, without contact** (2026-12-28; [ADR 0010](../adr/0010-the-resting-place.md)): `tawami_rest`, Newton's method, in the second bundle. It has a solver of its own and not hisab's
      ([ADR 0013](../adr/0013-a-solver-of-its-own.md)). Chains, strips and cloths in wrinkles end within 1e-10 m of their formulas and of the second calculation, and never on a ridge.
- [x] **1.4 Simple bodies** (2026-12-28): ball, box, disc, capsule, floor. Contact that adds no speed and lets nothing in, and rubbing ([ADR 0014](../adr/0014-contact-is-a-plane.md)). Slopes, grooves, a rope around a bar and
      a point that leaves a ball against their formulas.
- [x] **1.5 Contact between the points** (2026-12-28): threads and faces are held where they come nearest to a body ([ADR 0015](../adr/0015-threads-and-faces-are-held.md)). The law of the lever, and the lowest places against many others. The edge of
      the stool doesn't show any more.
- [x] **1.6 Into a model** (2026-12-28): `tawami_to_katachi`, a part of katachi with both sides visible, places in the texture along the threads, and a second layer for thickness
      ([ADR 0016](../adr/0016-a-cloth-in-a-model.md)). Against the volume and the light of a board and of a pipe, and by katachi's own check.
- [x] **2.1 The cloth and itself** (2026-12-28): `tawami_each_other`. Points against faces and threads against threads, at any speed, with thickness and rubbing, and a rule of its own that lets nothing pass
      ([ADR 0017](../adr/0017-cloth-on-cloth.md)). A second program looks for the moment of passing in every small step and finds none. Beyond the plan: rubbing that remembers, and a rule for contact that also brought cloths on bodies to rest
      ([note 010](../architecture/010-rubbing-needs-a-memory.md)).
- [x] **2.2 The resting place, with contact** (2026-12-28): `tawami_rest` for what lies on bodies and on itself, with rubbing ([ADR 0018](../adr/0018-props.md)). A strip over an edge against its formula, and a judge from outside. Most cloths get there, and the others
      come out no worse ([note 012](../architecture/012-what-keeps-a-place-from-being-found.md)). Beyond the plan: how many small steps a tight string needs ([note 011](../architecture/011-a-known-force-can-build-up.md)).
- [x] **2.3 The stool** (2026-12-28): `docs/examples/stool.cyr` makes katachi's stool with a cloth on it, and `tests/stool.tcyr` holds it to the terms above. It is an example of this library and not of katachi's as planned: katachi can only take a release.
      Once 0.1.0 is tagged, its own stool can have one.
- [x] **Release 0.1.0** (2026-12-29)

## 0.2.0 — Real fabrics, in real time ✅

*Done when* 1,024 points with 20 small steps take 4 ms or less on eight cores, contact included, with the same bits as on one; and six fabrics have numbers with a
source.

*What came of it*: the fabrics are nine, the bits are the same, and a frame takes 0.4 to 0.6 ms in the air, 1.9 on a body, and 3.2 to 3.7 where the cloth touches itself as well. How it is elsewhere, and what could still help, is in [`state.md`](state.md#speed).

- [x] **3.1 Strips and seams** (2026-12-29) for any mesh, and threads: `tawami_threads`. One way to cut for cloths of every shape, ropes and nets numbered at random ([ADR 0006](../adr/0006-strips-for-threads.md)), a crew that waits for tasks and not for threads
      ([ADR 0019](../adr/0019-a-crew-that-waits-for-tasks.md)), and contacts in rounds ([ADR 0020](../adr/0020-contacts-in-rounds.md)). Beyond the plan: one core is faster, too: 1.2 to 1.5 times without cloth on cloth, and 1.6 to 2.3 times with it, from tighter loops and a new search. That part was held against 0.1.0 bit by bit
      ([note 013](../architecture/013-one-knot-says-nothing.md)).
- [x] **3.2 Fabrics** (2026-12-29): `tawami_fabric`, nine woven ones with mass, stretch along both threads, shear, bending and thickness, all from one paper ([ADR 0025](../adr/0025-each-number-from-the-right-instrument.md), [guide](../guides/fabrics.md)). Put through a laboratory's tests, a cloth of each gives back what was measured. Beyond the plan: all nine in a drape
      tester beside the real ones, off by 0.05 in the mean where they reach from 0.22 to 0.65 ([note 015](../architecture/015-how-far-a-drape-can-be-foretold.md)).
- [x] **3.3 Wind** (2026-12-29), through pavan's fields: `tawami_air`, `tawami_wind`, `tawami_wind_at`. Every face is a flat plate and every rope a cylinder in the stream ([ADR 0021](../adr/0021-the-air-meets-plates.md)), and still air slows what falls. Plates, cylinders, a falling sheet and hanging ropes against their formulas; `tawami_rest` in a wind.
      A flag flaps by itself ([note 014](../architecture/014-what-flaps-has-no-rest.md)).
- [x] **3.4 Rest** (2026-12-29): what doesn't move costs nothing, once `tawami_sleep` is called ([ADR 0023](../adr/0023-what-touches-sleeps-together.md)). And `tawami_rest` works in packs, four numbers at a time and on several threads ([ADR 0022](../adr/0022-packs-for-the-last-calculation.md)): a turn for 45 × 45 points takes 16 ms with eight threads, where it took 126. What still makes the stool's cloth take most of a
      minute are its many turns, for one face across the rim of the seat. Beyond the plan: tiles in place of a grid for the search ([ADR 0024](../adr/0024-tiles-say-who-is-near.md)), towards the 4 ms. They were reached with 3.5.
- [x] **3.5 Four at a time** (2026-12-29), beyond the plan: the hottest loops in machine code with AVX2, written by a script, with the same bits as the loops in Cyrius ([ADR 0026](../adr/0026-four-at-a-time-in-machine-code.md)), and less waiting between tasks. One thread is four to five times as fast, and eight threads take 3.7 ms where they took 9.
- [x] **Release 0.2.0** (2026-12-29)

## 0.3.0 — Soft solids ✅

*Done when* a rubber block that is pressed and one that hangs agree with their formulas, and the shape's surface follows.

- [x] **4.0 Nothing dips in** (2026-12-29), added by the maintainer after 0.2.0: threads and faces get no deeper than 0.01 mm into a body, at any speed ([ADR 0027](../adr/0027-nothing-dips-in.md)). In 14 of 1,706 random worlds they were 0.1 to 2.5 mm deep.
- [x] **4.1 A lattice in any closed shape** (2026-12-29), and the surface goes along: `tawami_solid`, `tawami_solid_put`, `tawami_solid_surface`; from a katachi part and back. Cubes in place of tetrahedra, after a trial ([ADR 0028](../adr/0028-cubes-not-tetrahedra.md)). What is filled of each cube is exact, and so are the mass and its middle.
- [x] **4.2 Rubber's law** (2026-12-29), for foam, jelly and rubber ([ADR 0029](../adr/0029-rubbers-law-cube-by-cube.md), [guide](../guides/soft-solids.md)), with dravya's numbers (`tawami_from_dravya`), and an example, a cord that carries twenty kilograms. A block that is pressed and one that hangs agree with their formulas, and the shape's surface follows. Beyond the plan: kernels for cubes, a
      rule for the number of small steps ([note 017](../architecture/017-few-steps-make-a-solid-soft.md)), and 1,200 scrambled blocks, to see which find back.
- [x] **4.3 Solids in contact** (2026-12-29) with bodies, cloth and each other ([ADR 0030](../adr/0030-a-solid-touches-with-its-surface.md)). Their surface is a coat of threads and faces, whose corners ride on the cubes, so everything that is there for cloth works for solids as well. Slopes, towers, a groove, a ball in a vice and a lump in a cloth against their formulas. Beyond the plan: why a ball drove itself ([note 018](../architecture/018-what-learns-slowly-drives.md)),
      and a finer judgement of what has passed through what, for cloth too.
- [x] **Release 0.3.0** (2026-12-29)

## 0.4.0 — Dents and tears ✅

*Done when* a steel strip that is bent too far springs back as far as the formula says, and a cloth tears where it is pulled hardest.

- [x] **5.1 What stays bent** (2026-12-29), at dravya's limits. `tawami_sheet`, for metal, paper and plastic ([ADR 0031](../adr/0031-a-sheet-remembers-its-bends.md), [guide](../guides/sheets.md)): a strip of steel springs back as far as the formula says. `tawami_solid_yields`, for clay, wax and soft metals ([ADR 0032](../adr/0032-a-cube-takes-on-a-form.md), [guide](../guides/soft-solids.md#what-keeps-a-dent)). Beyond the plan: no point of a lattice weighs next to nothing any more, which cured a rare blow-up of all solids.
- [x] **5.2 What parts.** (2026-12-29) Cloth along its threads (`tawami_tears`, [ADR 0033](../adr/0033-a-tear-goes-by-energy.md)) and solids between their cubes (`tawami_solid_tears`, [ADR 0034](../adr/0034-a-solid-tears-between-its-cubes.md)), by strength where they are whole and by energy where they have torn ([guide](../guides/tearing.md)).
- [x] **Release 0.4.0** (2026-12-30)

Left out of it: sheets of metal and paper that tear. `tawami_tears` refuses them.

## 0.5.0 — Grains and snow ✅

For games: grains are points of this library ([ADR 0035](../adr/0035-grains-are-points-of-this-library.md)), as the maintainer decided on 2026-12-30.

*Done when* dry sand rests at the angle that was said, in 3D, and a cloth carries a heap of it.

- [x] **6.1 Sand and solids in 3D in pravash** (2026-12-28, ahead of the others, for its 2.2.0), for what is computed beforehand
- [x] **6.2 Grains** (2026-12-30) among themselves and with bodies: `tawami_sand`, `tawami_grain` ([guide](../guides/sand.md)). A heap stands as steeply as was said and comes to rest to the last bit, and a bin carries its sand with its walls, as in Janssen's experiment ([note 023](../architecture/023-what-makes-a-heap-stand.md)). Beyond the plan: heaps sleep, and points that lie on a body
      are held four at a time.
- [x] **6.3 Grains meet cloth and solids** (2026-12-30), and each pushes the other: a hammock with gravel, a bag whose rim carries all that is in it, a heap that sleeps on jelly. What a cloth needs for that is small steps ([note 024](../architecture/024-what-carries-much-wants-small-steps.md)). Beyond the plan: a search that takes thin and thick things each by their own measure, and so finds 70 times fewer pairs.
- [x] **6.4 Grains that stick** (2026-12-30), by a strength in Pa ([ADR 0036](../adr/0036-what-has-touched-may-hold.md)): a block parts at what it was given, a wall of wet sand stands as high as it may, and snow falls loosely and packs when it is pressed ([note 025](../architecture/025-how-grains-hold-together.md)).
- [x] **Release 0.5.0** (2026-12-30)

Left out of it: grains that stick to bodies and cloth, and sand as heights over the ground.

## 0.6.0 — Hair ✅

Asked for by the maintainer on 2026-12-30, for games. Until then nobody had it: this roadmap had it out of scope, ayatsuri's pointed to kiran, and kiran's to a graphics
card. The **movement** of hair is this library's, where it grows and how it is combed is ayatsuri's (its 0.7.0), and drawing it is soorat's (S7, done in its 2.3.0). It comes before the
engine, by the maintainer's word of the same day, as it needs nobody else. The phases keep the numbers they had, so 8.1 comes before 7.1.

*Done when* a head with 300 leading strands, down to its shoulders, turns by 90° in half a second: no strand is in the head or the neck, none is longer than it was by more
than 1 %, waves are still waves when it hangs again, and a frame takes 2 ms or less with eight threads, with the same bits as with one.

**What is there already.** `tawami_rope` with `tawami_bend` swings and bends as a beam does, `tawami_lead` takes held points along, `tawami_thick` keeps it out of balls and
capsules, `tawami_wind` moves it, and what lies still sleeps. 300 ropes of 16 links on a head take 5.2 ms with one thread and 1.8 with eight (8.1). A ponytail or a few locks can be made with 0.5.0.

**What wasn't.** A rope only wants to be straight, so nothing held a wave or a curl before 8.2. `tawami_each_other` looks at every thread that is near, which is too dear for hair. And
nobody could draw it.

- [x] **8.1 A trial, and which method** (2026-12-30). A strand is worked out as a whole in each small step: all its lengths at once, and links with a direction that twist as if at rest ([ADR 0037](../adr/0037-a-strand-is-solved-whole.md),
      [note 026](../architecture/026-hair-is-stiff-in-one-thing-only.md)). Of six ways it is the only one that is right with few small steps: 10 in a frame for 16 to 32 links, 0.7 mm off while the hair is thrown about, and at rest, with 20 links, within 0.1 mm for a hook and 0.7 mm for a curl of 20 cm by the second calculation. In the trial 300 strands of 16 links take 0.2 ms with eight threads, and 1,000 take 0.7.
- [x] **8.2 A strand with a shape** (2026-12-30): `tawami_strand`, with kernels for four strands at a time, and the numbers of hair in `tawami_fibre_hair` ([guide](../guides/hair.md)). Sleep, the energy, `tawami_rest` and `tawami_steps_wanted` know it. It bends by the formula of a beam (0.13 % off with 20 links), the silicone rods hang where `hanging.py` has them (0.1 mm for a hook and 0.7 for one that winds, with 20 links), a curl gets longer by the formula of a spring (1.6 % off with 24 links in a turn), and all go back.
      Where a small step is too long for how stiff a strand is, it takes two of its own, and is made softer when that isn't enough: hair with 16 links wants 5 small steps in a frame, and with 32 it wants 18. The trial had chosen masses that are added instead, and with tight curls that won energy from nowhere ([note 026](../architecture/026-hair-is-stiff-in-one-thing-only.md)).
- [x] **8.3 A head of hair in one call** (2026-12-30): `tawami_hair`, with roots that are led (`tawami_hair_lead`) or jump, wind, sleep, and links that touch bodies when they are told to ([guide](../guides/hair.md)). The goal above holds without 8.4: with 300 strands no link gets into the head or the neck, none is longer by more than 0.3 %, their waves are back within 5 mm, and a frame takes 0.7 ms with eight threads. A fuzzer finds nobody in a body.
      As bodies stand still, a figure that walks carries its whole world along (`tawami_carry`, [ADR 0038](../adr/0038-the-world-is-carried.md)). That goes for cloth as well.
- [x] **8.4 Hair among hair** (2026-12-30), by a grid for each head ([ADR 0039](../adr/0039-hair-among-hair-by-a-grid.md), [note 027](../architecture/027-what-a-grid-sees.md)). Where strands crowd they push each other apart, with the pressure that was measured in a real ponytail, slow each other down, and shelter each other from the wind. A ponytail of 200 strands hangs as wide as the real one within a tenth. Hair over a shoulder is as thick as its weight lets it be: its middle is 2.7 mm high, where the formula for its weight alone has 2.6, and up to 1.3 cm are possible. A frame takes 21 % longer with one thread, and with eight 25 to 31 %.
- [x] **8.5 What is drawn** (2026-12-30): `tawami_hair_sow` and `tawami_hair_drawn` ([ADR 0040](../adr/0040-hairs-that-are-drawn.md), [guide](../guides/hair.md)). Between the strands lie the many that are seen, each between three of them. They come as rows of f32 points with a breadth, evenly spread, with small curls and stray ends if wanted, and for a far figure fewer and broader ones. Where neighbours part they don't run through the head. 10,000 hairs take 0.45 ms with eight threads.
  - soorat draws them since its 2.3.0 (**S7**, `SrHairPipeline`). [A small renderer](../../scripts/probes/hair/picture.cpp) of this library's shows without a graphics card what they look like. Where the roots are on a figure is ayatsuri's 8.1.
- [x] **Release 0.6.0** (2026-12-30)

Left out on purpose: wet hair, combing by hand in a game, cutting it, and fur all over a body. Short fur is a matter of drawing.

## 0.7.0 — In the engine ✅

Until 2026-12-30 it was 0.6.0, before hair. What it waited for is there: kiran 2.0.0 was released on 2026-12-31, and the maintainer gave the word the same day; soorat changes the points of a mesh (S2) and draws hair (S7) since 2.3.0, and the
newest is 2.4.2.

*Done when* a flag in a kiran scene blows in pavan's wind, and a ball thrown at it stops.

*What came of it*: both, and a picture of them that kiran has drawn ([guide](../guides/cloth-in-kiran.md)). The ball is stopped by a sheet that is held at its corners; a flag that is held at one side lets it slip by, slower.

- [x] **7.0 Bodies that move and give way** (2026-12-31), in this library ([ADR 0041](../adr/0041-a-body-sees-who-goes-along.md), [guide](../guides/bodies-that-move.md)). Until then all of them stood still, so a ball that is thrown couldn't meet a flag, and 7.1 and 7.3 stand on it. A body goes where it is led, what touches it goes along, and one with a mass is pushed back, by the laws of impact.
      Worlds with bodies that are led and worlds that are carried end alike but for rounding, for cloth, jelly, grains and ropes
- [x] **7.1 A component for kiran** (2026-12-31), and impetus's bodies pushed back ([ADR 0042](../adr/0042-a-world-for-each-cloth.md)). It is made here, in `engine/`, against kiran's released bundles, and goes to kiran as a [request](kiran-cloth.md) (S5), with two words for levels
- [x] **7.2 On the screen** (2026-12-31): cloth and ropes as shapes that change, which kiran 2.0.0 can show already. Hair isn't shown in kiran yet: soorat draws it, and it needs a place in kiran's renderer and a component ([request](kiran-cloth.md#4-later))
- [x] **7.3 Clothes** (2026-12-31) on a figure of ayatsuri, by the capsules of its phase 7.3, and sound through garjan
- [x] **Release 0.7.0** (2026-12-31). Beyond the plan: katachi 0.9.0, hisab 3.6.2 and dravya 2.2.1, by the maintainer's word

## 0.8.0 — Hardening

As katachi has it: first what is there is made hard, and then, with 0.9.0, it is frozen (the maintainer, 2026-12-31). Nothing new is added, and no call changes.

*Done when* no call can be brought to crash by a number, a refused allocation or a full world, and everything public is on one page.

- [ ] **9.1 The hardening pass** (P(-1))
  - [x] Each call with numbers that it wasn't meant for, and with one allocation refused at a time (2026-12-31, [tests/every.cyr](../../tests/every.cyr)). Three calls crashed, one scene never ended, seven calls left something behind when they were refused,
        and one that ran out of memory lost the world
  - [ ] **What is flung far away costs too much.** When the upper edge of a cape of 625 points, which touches itself, is led 5 m away within one frame, that frame takes some 15 s on a busy machine, as everything flies past everything. It was a minute. The search for pairs should go
        by the way that each part sweeps, and not by how far it goes. Tried and no good: to ask each crossing pair only once instead of for each part of the step. Then more of them are stopped for nothing, clumps grow, and it takes four times as long
  - [x] Dead code (2026-12-31): four functions and a constant were named by nobody
  - [x] How much of the code the suites run (2026-12-31): 1,567 of 1,575 functions with the fuzzers, and all public ones. Seven of the other eight have suites now: lumps under a plate, and a cut that has a hole in it
  - [ ] **A soft solid under a very fast plate gets into the floor.** Three boxes of jelly, on which a plate comes down with 20 m/s until there is half a millimetre left: 9.3 mm deep in the floor, with 30 small steps and with 60, and 22 with ten. Nothing that stands still
        should give way to what moves. With 2 m/s it doesn't (`tests/pressed.tcyr`). It was so in 0.7.0
  - [x] Before and after (2026-12-31): a falling cloth takes 0.09 % more instructions than in 0.7.0, and a room with everything in it ends with the same bits
- [x] **9.2 Security audit** (2026-12-31): [what was found](../audit/2026-12-31-audit.md), and what stays
- [ ] **9.3 Documents**
  - [x] [All calls](../reference.md) on one page, written from the comments (2026-12-31)
  - [ ] The guides read against the code
- [ ] **Release 0.8.0**

## 0.9.0 — Freeze

*Done when* the gate names every call, constant or record that is gone, has changed or is new.

- [ ] **10.1 Names and shapes of the calls are settled**, with what comes up in kiran, ayatsuri and wherever else tawami is used: [the list](before-the-freeze.md)
- [ ] **10.2 The calls are frozen**: names, arguments, constants and records, in a file that the gate compares with the code
- [ ] **Release 0.9.0**, then only repairs

## 1.0.0 — Stable

- [ ] Every public function documented and tested, 80 % coverage or more
- [ ] The same bytes for every sample on three targets, and the same bits for 1, 2, 4 and 8 threads, in CI
- [ ] A stated mistake for every quality, held by the gate
- [ ] No crossing triangles in any sample, counted by a second program
- [ ] Hostile input fuzzed
- [ ] Benchmarks recorded
- [ ] Two users: katachi, and kiran or the frontend

## For every release

- **The pins stay**: cyrius and the libraries keep their versions until the maintainer moves them, for all projects together.
- It is tried from a fresh project through a tag in a clone before it is tagged (`bash scripts/fresh.sh`). That has a cache of its own: the trial of 0.7.0 stayed in cyrius's in place of the release, and ayatsuri got it from there (2026-12-31).

## Out of scope for 1.0

- Hair one by one, 100,000 on a head: 0.6.0 moves some hundreds that lead the others. Sewing patterns, knitted cloth thread by thread
- Rigid things that break into rigid pieces
- Strength of buildings and machines
- A graphics card, unless somebody needs more than M3 gives
