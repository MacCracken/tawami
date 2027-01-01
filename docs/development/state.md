# tawami — Current State

> Refreshed every release. CLAUDE.md is preferences/process/procedures
> (durable); this file is **state** (volatile).

**Last updated**: 2026-12-31

## Version

**0.8.0**, 2026-12-31: M9, hardening ([roadmap](roadmap.md)). Before it, on 2026-12-31, 0.7.0 with M7, in the engine, on 2026-12-30 0.6.0 with M8, hair, 0.5.0 with M6, sand and snow, and 0.4.0 with M5, dents and tears, and all on 2026-12-29 0.3.0 with M4, soft solids, 0.2.0 with M3, real fabrics in real time, and 0.1.0 with M1 and M2.

## Where it stands

- **M0 is done**: the repository, the decisions, and the probes' answers.
- **Phase 1.1 is done**: points, springs, ropes, small steps, and settling. A hanging tape, chains and nets rest within 1e-10 m of where they should.
- **Phase 1.2 is done**: bending, twist, and cloths with the numbers of a fabric. A beam sinks as its formula says, with a mistake of 1/n² for n links.
- **Phase 1.3 is done**: `tawami_rest`, the last calculation, in the second bundle. It takes a world that has settled a little to its exact resting place: 1e-13 N is left on a cloth, also on
  one in wrinkles that never rests by small steps.
- **Phase 1.4 is done**: floor, ball, capsule, disc and box, which stand still. A point that is outside stays outside, at any speed; rubbing follows Coulomb's law; what lies on something rests exactly.
- **Phase 1.5 is done**: threads and faces touch bodies as well, so the edge of a seat doesn't show between the points.
- **Phase 1.6 is done**: `tawami_to_katachi` makes a part of a katachi model from a cloth, with both sides visible, a texture along the threads, and a thickness. With it M1 is done.
- **Phase 2.1 is done**: with `tawami_each_other`, cloths and ropes touch themselves and each other, and nothing passes through anything.
- **Phase 2.2 is done**: `tawami_rest` also for what lies on bodies and on itself. A ten-billionth of a newton is left, and every contact is within a nanometre of its distance.
- **Phase 2.3 is done**: katachi's stool wears a cloth. The seat carries exactly its weight, nothing of the stool pokes through, and it doesn't go through itself. With it M2 is done.
- **Phase 3.1 is done**: `tawami_threads`. A world is worked on by several threads, contact included, and has the same bits for any number of them. How fast that is stands [below](#speed).
- **Phase 3.2 is done**: `tawami_fabric`, nine woven fabrics with measured numbers from one paper ([ADR 0025](../adr/0025-each-number-from-the-right-instrument.md)). In a drape tester they come within 0.05 of the real ones in the mean, where these reach from 0.22 to 0.65 ([note 015](../architecture/015-how-far-a-drape-can-be-foretold.md)).
- **Phase 3.3 is done**: `tawami_air` and wind. Faces are flat plates and ropes are cylinders in the stream, still air slows what falls, and `tawami_rest` works in a wind. pavan gives the numbers ([guide](../guides/wind.md)).
- **Phase 3.4 is done**: `tawami_rest` works in packs and on several threads ([ADR 0022](../adr/0022-packs-for-the-last-calculation.md)), and what doesn't move sleeps when the program wants it ([ADR 0023](../adr/0023-what-touches-sleeps-together.md)).
- **The hottest loops are in machine code** for x86-64 with AVX2, written by a script, with the same bits as the loops in Cyrius ([ADR 0026](../adr/0026-four-at-a-time-in-machine-code.md)).
- **Phase 4.0 is done**, the first of 0.3.0: threads and faces don't get deeper than 0.01 mm into a body, at any speed ([ADR 0027](../adr/0027-nothing-dips-in.md)).
- **Phase 4.1 is done**: `tawami_solid` lays a lattice of cubes in any closed shape, also in a part of a katachi model, with the shape's mass in the right places, and its surface goes along ([ADR 0028](../adr/0028-cubes-not-tetrahedra.md)).
- **Phase 4.2 is done**: rubber's law holds a solid together, for foam, jelly and rubber ([ADR 0029](../adr/0029-rubbers-law-cube-by-cube.md), [guide](../guides/soft-solids.md)), with numbers from dravya if one likes. A block that is pulled, pressed or hangs agrees with its formula.
- **Phase 4.3 is done**: solids touch bodies, cloths, ropes and each other, with their own surface ([ADR 0030](../adr/0030-a-solid-touches-with-its-surface.md)). Slopes, towers, a groove, a ball in a vice and a lump in a cloth agree with their formulas. With it M4 is done.
- **Known limits**: a cloth that hangs out from between two bodies with 0.1 mm of play or less doesn't come to rest ([note 015](../architecture/015-how-far-a-drape-can-be-foretold.md)). With too few small steps a cloth in wrinkles doesn't come to rest, and doesn't stay where `tawami_rest` has put it ([note 007](../architecture/007-wrinkles-need-short-steps-to-rest.md)).
  In loose heaps with a billion times stiffer springs beside soft ones, `tawami_rest` may run out of turns; it says how much force is left.
  With contact, `tawami_rest` doesn't always get there: of 368 random scenes 354 did (352 in 0.3.0 and 0.1.0, 355 in 0.2.0), and the others come out no worse ([ADR 0018](../adr/0018-props.md)). It takes most of a minute for the stool's cloth of 45 × 45 points. When the world moves on
  after it, a cloth on a body creeps by some thousandths of a millimetre in half a second. Light, tight strings need more small steps than others once they have learned, and stiff, fine strips many more ([note 011](../architecture/011-a-known-force-can-build-up.md)). Of 23 cloths on a body with 40 small steps in a frame, one still trembles by 16 thousandths of a millimetre in a second; 18 don't move at all
  ([note 010](../architecture/010-rubbing-needs-a-memory.md)). Of 96 cloths that fell on a small table and on themselves, 12 have more than 5 mN left after some three seconds, and the worst 31. Before phase 4.3 it was 7, and 20; the middle one is the same, 1.6 mN, and a difference like that comes by chance in one of six tries, so it isn't settled whether they got worse.
  In a heap or a stack of many layers a few millinewtons are left, and it creeps by up to a tenth of a millimetre in a second; with 80 it is a few thousandths. Cloths that are sewn together by springs without a length push each other apart at the seam. A knot that is pulled very tight may stay pressed flat ([note 013](../architecture/013-one-knot-says-nothing.md)). No part of a cloth shelters another from the wind, the air has no mass, and how often a flag flaps hasn't been compared with a real one ([ADR 0021](../adr/0021-the-air-meets-plates.md)). In a smooth wedge of a few degrees `tawami_pressure` says too little ([note 008](../architecture/008-between-two-bodies.md)).
  Stiff solids want many small steps: rubber in cubes of a centimetre 765 in a frame for a mistake of 1 %, jelly 85 ([note 017](../architecture/017-few-steps-make-a-solid-soft.md)). One that is scrambled by more than one and a half of its cubes may stay in a wrong form, and a bar one cube thick twists by itself when it is pulled to more than some 1.2 times its length between two clamps ([ADR 0029](../adr/0029-rubbers-law-cube-by-cube.md)). `tawami_rest` leaves solids where settling has put them.
  A ball that is pressed flat needs cubes: with one between the middle and the rim of the place that is pressed it is a fifth too stiff, with two 4 % ([ADR 0030](../adr/0030-a-solid-touches-with-its-surface.md)). When solids hit each other hard, a tenth to a quarter of the spin gets lost with 40 small steps in a frame. The legs of a U that are less than a cube apart can go through each other. Solids don't feel the air.
  Around the end of a tear a light cloth gets too long with few small steps, and tears up to a tenth too early, or jerks ([note 021](../architecture/021-forces-are-right-before-lengths-are.md)). A sheet can't tear yet.
  Solids tear along their cubes, so a slanting tear has steps. What bends with one cube across it tears too late, by up to 1.4 times the pull, and so does everything with too few small steps. A block of 125 cubes that breaks takes 57 ms for a frame in the mean while its pieces lie on each other, and one of 1,000 cubes in hundreds of pieces takes seconds ([ADR 0034](../adr/0034-a-solid-tears-between-its-cubes.md)).
  A solid that yields flows too much with fewer small steps than `tawami_steps_wanted` asks for, no cube of it is ever pressed to less than half its height, and of lumps that hit something with 8 to 16 m/s single points get up to 3.5 times as fast for a moment, with 1,200 small steps in a second (120 trials; 12 times before a mistake was found, [note 022](../architecture/022-what-has-just-parted-isnt-apart.md)) ([ADR 0032](../adr/0032-a-cube-takes-on-a-form.md)).
  In a sheet bending and pull don't know of each other, a wide one is as soft as a strip, and a pull along metal that is held at both ends builds up slowly ([ADR 0031](../adr/0031-a-sheet-remembers-its-bends.md)). Cloth and sheets that spin freely with fewer small steps than `tawami_steps_wanted` asks for, and without drag, build up waves and win energy; with that many they don't.
  Sand is of balls that don't turn: single ones don't roll. Fine grains need more small steps than coarse ones, and a deep bed of them gets a little too dense with too few ([note 023](../architecture/023-what-makes-a-heap-stand.md)). A cloth that carries much heavier grains trembles with too few small steps, and throws them out with far too few ([note 024](../architecture/024-what-carries-much-wants-small-steps.md)): `tawami_steps_wanted(&w, 0.1)` says how many it takes.
- **Phase 5.1 is done**: sheets of metal, paper and plastic stay bent, drawn out or twisted when it was too much for them (`tawami_sheet`, [ADR 0031](../adr/0031-a-sheet-remembers-its-bends.md), [guide](../guides/sheets.md)), and solids keep a dent (`tawami_solid_yields`, [ADR 0032](../adr/0032-a-cube-takes-on-a-form.md), [guide](../guides/soft-solids.md#what-keeps-a-dent)).
- **Phase 5.2 is done**: cloth tears along its threads (`tawami_tears`, [ADR 0033](../adr/0033-a-tear-goes-by-energy.md)), by the numbers of a strip test and a trouser test, and solids break between their cubes (`tawami_solid_tears`, [ADR 0034](../adr/0034-a-solid-tears-between-its-cubes.md)), by their strength and what tearing takes ([guide](../guides/tearing.md)). With it M5 is done.
- **Phase 6.2 is done**: sand, as grains that are points of this library (`tawami_sand`, `tawami_grain`, [ADR 0035](../adr/0035-grains-are-points-of-this-library.md), [guide](../guides/sand.md)). 
- **Phase 6.3 is done**: grains on cloth, in bags and on solids, each pushing the other. 
- **Phase 6.4 is done**: grains that stick, by a strength ([ADR 0036](../adr/0036-what-has-touched-may-hold.md)), for wet sand and snow. With it M6 is done.
- **Phase 8.1 is done**, the first of 0.6.0: a trial of six ways to move hair, and the decision for one ([ADR 0037](../adr/0037-a-strand-is-solved-whole.md), [note 026](../architecture/026-hair-is-stiff-in-one-thing-only.md)).
- **Phase 8.2 is done**: strands with a shape (`tawami_strand`, `tawami_fibre_hair`, [guide](../guides/hair.md)). A strand with too few small steps is softer than it should be, which `tawami_steps_wanted` tells. One at which a spring pulls wants twice as many ([guide](../guides/hair.md)). A chain of links can be flung right through a fold, and springs back from there with energy from nowhere, once.
- **Phase 8.3 is done**: a head of hair in one call (`tawami_hair`), wind for strands, and worlds that are carried along with a figure (`tawami_carry`, [ADR 0038](../adr/0038-the-world-is-carried.md)).
- **Phase 8.4 is done**: hair among hair, by a grid and a measured pressure (`tawami_hair_crowds`, [ADR 0039](../adr/0039-hair-among-hair-by-a-grid.md)). It sees nothing that is finer than a cell, 2.5 cm for 300 strands.
- **Phase 8.5 is done**: the many hairs that are drawn, between the strands that move (`tawami_hair_sow`, `tawami_hair_drawn`, [ADR 0040](../adr/0040-hairs-that-are-drawn.md)). soorat draws them since its 2.3.0 (S7).
- **Phase 7.0 is done**, the first of 0.7.0: bodies that move, and that give way (`tawami_body_lead`, `tawami_body_gives`, [ADR 0041](../adr/0041-a-body-sees-who-goes-along.md), [guide](../guides/bodies-that-move.md)). With cloth that touches itself a fast body may be up to 1.5 mm deep in it for a frame or two, with 20 small steps in one. Between two bodies that run into each other, what is there gets into one of them.
- **Phase 7.1 is done**: cloth and ropes as components for kiran, which meet impetus's bodies and push them back, in `engine/` ([ADR 0042](../adr/0042-a-world-for-each-cloth.md), [guide](../guides/cloth-in-kiran.md)). Each has a world of its own, and two don't touch. A rope doesn't pull at bodies. impetus lets a crate that was nudged rock for ever (filed there), and a cloth on one like that trembles with it; one that stands firmly is left alone.
- **Phase 7.2 is done**: cloth and ropes on the screen, by kiran's shelf and its renderer. Hair isn't shown in kiran yet.
- **Phase 7.3 is done**: clothes on a figure of ayatsuri, by its capsules, and sound by garjan. Whether it sounds right nobody has listened to. With them M7 is done.
- **Waits for kiran**: that it takes all of this, as a bundle with words for levels ([request](kiran-cloth.md)).
- **Phases 9.1 to 9.3 are done**, and with them 0.8.0: the hardening pass, the audit and the documents. Each public call is tried with numbers that it wasn't meant for, and with one allocation after the other refused (`tests/every.cyr`). What that and the [audit](../audit/2026-12-31-audit.md) (9.2) found is repaired: a frame that never ended,
  three calls that crashed, seven that left something half made, a world that was lost without memory, and what took time by the square of its number. What was flung far away in a cloth that touches itself took a minute for a frame ([ADR 0043](../adr/0043-what-is-flung-is-looked-for-by-its-way.md)), and soft solids under a fast plate got into the floor.
- **Next**: 0.9.0, which freezes the calls ([what has to be settled](before-the-freeze.md)).
- **Open, for the maintainer**: whether `tawami_rest` should be in the first bundle too, as it needs
  no other library ([ADR 0007](../adr/0007-two-bundles.md)). In the second one it brings ten warnings of the compiler with it when katachi isn't there ([ADR 0016](../adr/0016-a-cloth-in-a-model.md)).

## Toolchain

- **Cyrius pin**: `6.7.24` (in `cyrius.cyml [package].cyrius`)

## Tests

- 74 suites with 2,827 checks, on x86_64, aarch64 (qemu at home, a real processor in CI) and Windows (wine), and with checked array bounds. What they measure, 1,274 numbers, is the same on all of them to
  the last digit
- the second calculation, `tests/newton.cyr`: Newton's method with a full system of equations, which shares no code with the library
- a cloth in a model, against the volume and the light of a board and of a pipe, and by katachi's own check
- cloth on cloth, against the laws of impact, sliding and the lever, and against two second programs in `tests/cross.cyr`: one counts threads that go through faces, the other solves for the moment in which two parts would have met, in every
  small step
- the resting place with contact, against the equation of a beam for a strip over an edge, and by a judge that takes only the places from the library (`tests/judge.cyr`)
- the air: plates and cylinders at all angles, a falling sheet and hanging ropes against their formulas and a calculation by statics (`tests/wind.tcyr`), and pavan's axes and profile (`tests/pavan.tcyr`)
- the decomposition: against a plain one of a full table, 24 systems with a known solution to 2e-15, the same place to stop in 40, and the same bits in six ways of working (`tests/factor.tcyr`)
- the search: a block of tiles never claims more than is true in 600 shapes, and in 400 small steps nothing is nearer than the last search says, with all pairs asked (`tests/tiles.tcyr`)
- sleeping: a pendulum falls asleep between two times that a formula gives, what wakes whom, and a pile presses on the floor with its weight while it sleeps (`tests/nap.tcyr`, `tests/nap-pile.tcyr`, `tests/nap-others.tcyr`)
- the fabrics: their numbers against the paper's tables, worked out by another program, and a cloth of each in the cantilever test, a pull and a shear (`tests/fabric.tcyr`); a round piece in a drape tester, against the formula of a plate and a real one (`tests/drape-tester.tcyr`)
- several threads (`tests/threads.tcyr`): every task is done once, what is done at once has no point in common, and seven scenes agree in every word with 1, 2, 4, 8 and changing threads, and without kernels
- solids (`tests/solid.tcyr`, `tests/solid-part.tcyr`): what is filled of ten shapes and five parts of models against a formula for pyramids, each cube against a count of 64,000 places in it, and where the surface goes when the points are moved
- rubber's law (`tests/rubber.tcyr`, `tests/rubber-rest.tcyr`, `tests/rubber-moves.tcyr`): blocks that are pulled, pressed and hang, against their formulas; bars that stick out, a pad between two plates and a twisted bar, against a second calculation in another language (`scripts/probes/solid.py`); every force against the slope of the energy; how fast bars swing and sound runs; spin; and blocks that are flat, inside out or scrambled, which have
  to find back. Beside dravya's own law for rubber within 0.07 % (`tests/dravya.tcyr`)
- what of a solid touches (`tests/coat.tcyr`): the coats of seven shapes are closed, as large as the shapes, and no coarser than the cubes; and riders go where their cubes go
- solids that touch: what stands, slides, lies in a groove, is in a vice and is flung at edges (`tests/soft-touch.tcyr`); two that meet in the air, a tower, a block on a block, and a lump in a cloth (`tests/soft-pair.tcyr`); who sleeps and what wakes them (`tests/nap-soft.tcyr`); and a cloth on a solid that is brought to rest (`tests/rest-soft.tcyr`)
- what stays bent: the law of a crease against a section of fibres, slopes, stiffness and flow (`tests/bent.tcyr`); strips of steel and plastic against formulas (`tests/strip.tcyr`); and sheets as a whole: a beam, a fold, a twist, being led (`tests/sheet.tcyr`)
- what keeps a dent (`tests/dent.tcyr`, `tests/dent-bar.tcyr`): every force against the slope of the energy; a cube under a weight that comes and goes, against the law; clay and jelly that fall; and bars that are bent and let go, against a section of fibres
- what parts: every rule of a cloth that is cut at random against what its meshes say (`tests/tear.tcyr`); and the laboratory's tests, trousers in both directions, slits against another calculation, a strip that breaks, a heavy one at rest, and two pieces of which one falls (`tests/rip.tcyr`)
- what breaks: cuts through boxes, a ball and a ring, how many pieces there are, and whether their surface is closed and has the shape's volume in it (`tests/rift.tcyr`); a strip, a bar and a sheet with a slit against their formulas (`tests/rend.tcyr`, `tests/slit.tcyr`); and what the pieces do: they fall, slide on each other as Coulomb says, and sleep (`tests/shards.tcyr`)
- nothing dips in (`tests/dips.tcyr`): 1,772 threads and faces that are flung at a box, a ball, a disc and a gap, how deep they are by plain formulas in every small step, and the same without kernels
- the kernels (`tests/fours.tcyr`): contacts, looks, searches, cubes with and without forms of their own, riders, points on bodies and grains with random numbers, with them and without, to the last bit
- sand: how large and heavy grains are, two that hit each other against Coulomb's law, one on three others and one on the side of another against statics (`tests/grain.tcyr`); how steep heaps stand, and that they come to rest (`tests/sand-heap.tcyr`); what the floor of a bin carries, that in each small step nobody is overlooked, by looking at all pairs, sleep, and threads (`tests/sand.tcyr`); a bag whose rim carries all that is in it, grains that are thrown at a sheet with up to 16 m/s, and a heap on jelly (`tests/sand-on.tcyr`); and grains that stick: blocks that are pulled apart, walls against Mohr and Coulomb, and snow (`tests/sand-wet.tcyr`)
- eighteen fuzzers under poisoned memory: 600 random worlds with ropes, bends and cloths, some in air and some in a wind, each moved twice, first without kernels and then with them and by several threads, and 3,000 calls with odd numbers; 600 with bodies; 400 random worlds brought to rest, each twice,
  of which 40 are not reached and more than 60 would be an error; 400 with crumpled cloths that become parts of models, with 2,000 odd calls; 30 crowds that are thrown at each other, each small step looked at; 60 worlds with bodies and cloth on
  cloth; and 16 scenes with bodies brought to rest, of which 1 is not reached, and more than 2 would be an error
- the eighth: 30 random rooms in which cloths and ropes fall asleep, are touched and pushed, and wake (`tests/nap.fcyr`): who hangs together sleeps together, a sleeper doesn't move by a bit, nothing passes through anything, and several threads give the same bits
- the ninth: 1,500 random lumps that are filled, against the same formula, and as many that are broken, which are refused and leave nothing behind (`tests/solid.fcyr`)
- the tenth: 300 random lumps of any stuff that are thrown, crushed and held (`tests/thrown.fcyr`): none gets lost, and with kernels, without them and with several threads they end alike
- the eleventh: 24 random worlds in which solids are thrown at each other, at bodies and at cloths, in most of which each small step is looked at by the second program (`tests/bumps.fcyr`): nothing passes, nothing dips in, nothing wins energy, and all ways of working end alike
- the twelfth: 49 random sheets, thrown and crumpled (`tests/dent.fcyr`): nothing pulls harder than its law lets it, motion stays, no energy is won, and all ways of working end alike
- the thirteenth: 40 random worlds with lumps that yield (`tests/clay.fcyr`), in 36 of which one keeps a dent: no energy is won, motion stays, and all ways of working end alike
- the fourteenth: 48 random worlds with cloth that tears (`tests/tear.fcyr`), in 16 of which it does so by itself: nothing passes through anything, no energy is won, motion stays, and all ways of working end alike
- the fifteenth: 30 random worlds with solids that break (`tests/rift.fcyr`): nothing passes through anything, no piece gets into a body, no energy is won, motion stays, and all ways of working end alike. 1,000 more were run at home
- the sixteenth: 40 random worlds of sand, some with a cloth, ropes and jelly in it (`tests/sand.fcyr`), thrown, held, moved and let go: all grains that touch each other, a thread or a face are among the contacts, sand gains no more energy than a hard hit echoes for one small step, a sleeper doesn't move by a bit, and all ways of working end alike. 700 more were run at home
- strands (`tests/strand.tcyr`, `tests/strand-moves.tcyr`): a beam that sinks, rods of silicone and a curl as a spring, at rest; how fast one swings with few small steps and with many, what too few of them do, its momentum, a stiff one at a spring, 24 curls from soft to 300,000 times too stiff for a small step of which none wins energy, a root that is torn about, what it carries, and sleep. The kernels do as the loops do in 6,000 random ones, to the last bit (`tests/strand-fours.tcyr`)
- the seventeenth: 40 random worlds with strands (`tests/strand.fcyr`), held, thrown, jerked, tied together, with cloths and among bodies: nobody is lost or gets into a body, no energy is won in any frame in which nobody interferes, and all ways of working end alike. 1,600 more were run at home
- a head of hair (`tests/hair.tcyr`): the goal of 0.6.0 with 40 strands, curls that turn with their roots, a head that jumps, falling and leaning in the wind against formulas, links at a thin wall, and who sleeps
- hair among hair (`tests/among.tcyr`): a ponytail against photographs of a real one, how thick hair lies on the ground and over a shoulder against a formula, what 400 strands take of the wind, and that a head comes to rest without any drag
- hairs that are drawn (`tests/drawn.tcyr`): their curves against a parabola, how many there are in each square against its area, small curls against their radius and pitch, that a few are spread as well as all, how deep they are in a head that nods and walks, and the same bits by all ways of working
- a world that is carried (`tests/carry.tcyr`), against one at rest in which all that is held is led alike: a rope, a cloth and curls of hair, and the same flying freely in a layered wind
- the eighteenth: 30 random heads of hair (`tests/hair.fcyr`) that turn, walk and jump, among bodies and in the wind: nobody gets into a body, no strand is longer by a tenth, the hairs that are drawn lie where the strands are, and all ways of working end alike. 1,000 more were run at home
- bodies that move (`tests/moves.tcyr`), against a world that is carried the same way in which they stand still: cloth, jelly, grains and ropes on all five kinds end at the same places but for rounding. What is squeezed, who wakes, and bodies that are taken away (`tests/moved.tcyr`). And bodies that give way (`tests/pushed.tcyr`), against the laws of impact, a ball that comes to rest in a cloth, and a plate that speeds up under a point against Coulomb's law
- the nineteenth: 30 random worlds in which bodies are led about, and as many free balls (`tests/moves.fcyr`): nothing gets into the only body that moves, nobody wins energy, and all ways of working end alike. 180 were run at home
- cloth in kiran (`engine/tests/`): five suites with 33 checks against kiran's released bundles, on the same three targets: a flag in the wind, a ball and a sheet, a tarp on a crate, a rope against the formula of a chain, a flag on a pole that moves, a cape on bones that are made up, what a renderer is told, and how loud a flag is. By hand besides: a picture (`engine/picture.sh`), a person of ayatsuri's in a cape (`engine/clothes.sh`), and levels with a patched kiran (`engine/levels.sh`)
- each public call of both bundles (`tests/every.tcyr`) with odd numbers in place of each that it takes, and without memory: whoever is refused has to leave the world as it was, which is compared with one that nobody has asked. The twentieth fuzzer (`tests/every.fcyr`) has more of it under poisoned memory. All
  6,176 calls and 1,152 refused allocations were run at home
- all suites of 0.6.0 and the eighteenth fuzzer once with every block of memory ending at a forbidden page, at home: nothing reads or writes behind what it has
- twenty-one examples with the output they must print
- a small room with everything in it (`tests/room.cyr`), which takes each of the 112 kernels, on an emulated processor without AVX2 (qemu), where none may run: the same to the last bit
- `bash scripts/gates.sh` runs all of it in some three minutes, and in six when the machine is busy with other work. Most of that is qemu for aarch64. CI runs its sections at the same time, each on a machine of its own, aarch64 on a real one; as one job it took 16 minutes on GitHub

## Speed

The middle frame of a run, on a Ryzen 7 5800H with eight cores, measured on 2026-12-29 in moments when one of its 16 hardware threads had other work, and never more than 2.5:

| A frame of 20 small steps, ms | 0.1.0 | 1 thread | 2 | 4 | 8 |
|---|---|---|---|---|---|
| a cloth of 32 × 32 points in the air | 9.0 | 1.5 | 0.8 | 0.5 | 0.4 |
| the same, once it has learned | 17.6 | 2.4 | 1.3 | 0.8 | 0.6 |
| one of 64 × 64 in the air | 36.7 | 5.8 | 3.1 | 1.7 | 1.2 |
| 32 × 32, falling over a round table | 23.2 | 4.2 | 2.8 | 2.0 | 1.9 |
| 32 × 32 on that table, still swinging, learned | 30.0 | 4.6 | 3.0 | 2.1 | 1.9 |
| the same, and it touches itself | 85.7 | 8.7 | 5.3 | 3.7 | 3.2 |
| 32 × 32, falling over the table and touching itself | 121.2 | 9.6 | 5.6 | 4.2 | 3.7 |
| two of 16 × 16 on each other, some 2,000 contacts | 71.6 | 9.7 | 6.7 | 4.9 | 5.1 |
| 45 × 45 with 40 small steps, falling over the table and touching itself | 261.1 | 23.2 | 13.4 | 9.2 | 7.7 |

The goal of 0.2.0 was 4 ms for 1,024 points with eight threads, contact included. **It is met**: 0.4 to 0.6 ms in the air, 1.9 on a body, and 3.2 to 3.7 where the cloth touches itself as well. Before the kernels ([ADR 0026](../adr/0026-four-at-a-time-in-machine-code.md)) it was 9 ms there. Without AVX2, and on aarch64, one thread takes some four to five times as long as here.

These are the times of 0.2.0. Since then nothing dips into a body any more ([ADR 0027](../adr/0027-nothing-dips-in.md)). Measured by turns with 0.2.0 beside it, that takes 4 to 13 % more time with one thread. With eight the cloth that falls and touches itself takes 3.6 ms, as without it, and one that falls over the table 2.1 ms in place of 1.8. In the air there is no difference.

It isn't met by every scene. Where two cloths lie flat on each other, each point has some four contacts, and 512 points take 5 ms. More than four threads bring nothing there: a round of contacts is too short to share. Where a cloth falls and touches itself, eight threads are 2.6 times as fast as one, as a quarter of the time is work for one thread only.
Hair, on 2026-12-30, on the same machine while one or two of its 16 hardware threads had other work, on a head with a neck, in ms:

| | small steps | 1 thread | 8 |
|---|---|---|---|
| 300 strands of 16 links | 5 | 3.2 | 0.8 |
| the same, when they don't feel each other | 5 | 2.8 | 0.7 |
| the same as in the first, and the head walks and turns in the wind | 5 | 3.6 | 1.0 |
| 300 strands of 32 links | 18 | 20 | 4.5 |
| 10,000 hairs of the first are drawn, 17 points each | | 2.2 | 0.45 |

So the goal of 0.6.0, 2 ms for 300 strands with eight threads, is met by strands of 16 links.

Sand, on 2026-12-30, on the same machine when it was quiet, 20 small steps a frame, in ms:

| 4,096 grains of 1 cm | 1 thread | 8 |
|---|---|---|
| a block of them falls apart on a floor, the worst frame | 21 | 8.5 |
| the same, in the mean of 30 frames | 13.7 | 5.8 |
| at rest, and awake | 5.3 | 2.2 |
| asleep | 0.01 | |

That is 1.3 µs for a grain and frame at rest, and three to five where all of them hit each other. The goal of 10,000 in real time is met by several threads.

What could still help:
- **Kernels for sheets.** A frame of 1,024 points takes 14.3 ms with one thread and 2.3 with eight, where a cloth takes 2.1 and 1.0 at the same time on the same machine.
- **A quicker search for solids.** With two balls of 300 cubes on each other it takes half of a frame, and nearly all that it finds belongs to one ball. While a solid keeps its form, more or less, its own parts needn't be looked at for each other.
- **A kernel for contacts with riders**, and several threads for those of different solids.
- **Fewer pairs among pieces.** Whatever is near enough to be reached by the fastest point of the world is looked at. In a heap of a thousand crumbs that is 20 pairs for each face, and half of the time goes into asking whether they have another way past each other.
- **Rounds of contacts that are longer, or fewer**: there are 26 to 44, twice in a small step.
- **NEON for aarch64**, which the same script could write.
- **Fewer small steps where little happens.** It would change what comes out, and needs a rule with a stated mistake.

A lattice of 7,600 cubes in a ring with 1,536 corners is laid in 33 ms with its coat, and where its surface is takes 0.2 ms. A block of 1,000 cubes takes 2.7 ms for a frame of 20 small steps with one thread and 0.7 with eight, and one of 64 cubes 0.17 ms. Without kernels the first takes 39 ms. These and the next ones are of 0.4.0, on a quiet machine, and those of 0.3.0 beside it on the same day are the same within 5 %.

When solids touch, in ms: a block of 1,000 cubes takes 3.1 on a floor with one thread and 0.9 with eight. A ball of 300 cubes on a floor takes 2.9, two of them that fall over each other 16 with one thread and 4.2 with eight, and a cloth of 16 × 16 points over such a ball 10. Cloth pays next to nothing for it: 2 % more instructions where it falls on a table and on itself, and 0.5 % more in `tawami_rest`.

What yields: a ball of clay of 300 cubes on a floor takes 6.1 ms with one thread and 3.2 with eight, where one of jelly takes 2.9, and 14 in the frames in which it hits the floor with 4 m/s. Without kernels it takes five times as long.

A cloth of 1,024 points that could tear takes 0.4 ms more for a frame, with one thread and with eight, as one thread looks at all of its threads. While it tears a frame takes 2.0 ms in the mean and 3.7 at most.

A block of 1,000 cubes that could break takes 4.1 ms with one thread and 1.0 with eight, where one that can't takes 2.7 and 0.7. One of 125 cubes that falls on a bar with 4 m/s and breaks takes 57 ms in the mean over a second, and 137 at most, on one thread; with eight it is 51 and 93. An earlier version, in which a crumb fell another way, took 22 and 11 in the mean.

A world of 1,024 points that sleep takes 3 µs for a frame.

Wind adds some 5 ms to a frame of 32 × 32 points for one thread, and 0.8 for eight, measured with a load of 7.

A cloth of 32 × 32 points has 3,906 springs, 1,920 bends and 961 twists. A rope of 1,000 links takes 0.7 ms, with any number of threads, as it is one strip. `cyrius bench tests` has most of these scenes. **More threads than there are free cores make it slower**: before the kernels, with a load of 20, the cloth on the table took 29 ms with one thread
and 97 with eight.

In a turn of `tawami_rest` the stiffness is added up and decomposed at least once. In ms, with 4 to 10 of the 16 hardware threads busy with other work:

| | 0.1.0 | 1 thread | 8 |
|---|---|---|---|
| 33 × 33 points | 50 | 27 | 6.3 |
| 45 × 45 | 126 | 59 | 15.7 |

A cloth of 33 × 33 points in wrinkles comes to rest in 1.1 s with one thread and 0.36 with eight (0.1.0: 2.6). The stool's cloth of 45 × 45 points, which touches itself, takes 53 s with eight threads on a machine with a load of 16; it needs 490 turns with 1,550 decompositions, and nearly all of them for one face across the round rim of the seat.

The same cloth of 32 × 32 becomes a part of a model, with a thickness, in 3.2 ms, and katachi writes that part in 22 ms.

## Dependencies

- stdlib — see `cyrius.cyml`
- For `tawami_to_katachi` only, and so optional (feature `model`): katachi 0.9.0, and hisab 3.6.2 with it.
- For `tawami_from_dravya` only, which reads three numbers of a material (feature `stuff`): dravya 2.2.1
- For a suite and an example only (feature `wind`): pavan 2.1.1

## Users

None yet. katachi is to be the first ([ADR 0008](../adr/0008-the-stool-first.md)): with 0.1.0 tagged, its stool can have the cloth of `docs/examples/stool.cyr`.
