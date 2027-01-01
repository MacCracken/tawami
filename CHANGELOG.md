# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [0.8.0] - 2026-12-31

Hardening. Every public call was tried with numbers that make no sense, and with memory refused; what things cost when there are very many of them, or when they are very fast, was measured; and an audit says what can come from a stranger. A frame that never ended, three crashes, and much that was far too slow are repaired. Nothing new is in here but tests, and no call has changed.

**Take this version if anything is led about in your worlds**: one such scene never ended.

### Fixed
- **A frame could last for ever.** When a cloth lay on a ball and a corner of it was led past the ball and down (`tawami_lead`), its threads had to go into the ball, and the library waited for that to be put right. Now it goes on, and the cloth comes out within the next frames. Since 0.4.0, which had `tawami_lead` first.
- **A thing that is flung far away took far too long** ([ADR 0043](docs/adr/0043-what-is-flung-is-looked-for-by-its-way.md)). In a cloth of 1,000 points that touches itself, a corner that was 2 m away at once cost half a minute for two frames, and now 0.3 s. When the whole edge of a cape of 625 points is led 5 m away in one frame, that takes under 3 s instead of 67. To put a figure somewhere else, `tawami_jump` and `tawami_hair_jump` are still the right calls.
- **Three calls crashed on numbers that make no sense**: `tawami_cloth` and `tawami_sheet` with a mass so small that no point may have it, and `tawami_hair` with a number of hairs next to 0. Such fibres are refused now (`TAWAMI_ERR_VALUE`): `hairs` is 0, or at least 0.001.
- **`tawami_rest` lost the world when memory ran out** while it was getting ready, in a world with bodies or in a wind.
- **Who is refused changes nothing**, as `src/error.cyr` says. Seven calls left something behind: `tawami_hair` some of its strands, `tawami_hair_lead`, `tawami_hair_lead_each` and `tawami_hair_jump_each` some roots that had gone already, `tawami_hair_touches` some links that touched, `tawami_solid` its points, and `tawami_lead` a point that was held.
- **Soft solids under a fast plate were pressed into the floor**, by up to 39 mm when it came with some 20 m/s, and breaking ones by 4 mm with 2 m/s. What stands still has the last word now: in 180 random presses the deepest was 0.05 mm, and 0.44 in 44 of lumps that broke. Since 0.7.0.
- **Many solids, and many grains of two sands, took time by the square of their number.** 2,000 solids that tear take one second to make, where it was ten. To ask each of 80,000 grains that are of two sands in turn how large it is takes 0.15 s, where it was nine.
- Cloth in kiran has at most 40,000 meshes: a level that asks for a million is refused, and no longer stops the game.
- A cloth that tears far outside of the world says `TAWAMI_ERR_LOST`, as everything does that flies off, and not `TAWAMI_ERR_PLACE`.

### Changed
- Worlds in which something goes past a whole mesh in one small step end in other digits than before, as the search for pairs goes another way there. So do those with solids between a body that moves and one that stands still. All others are the same to the last bit.
- `engine/` takes kiran 2.0.1 and soorat 2.5.0, and its clothes ayatsuri 0.9.0.

### Added
- **Every public call is tried** with numbers that it wasn't meant for, and with one allocation after the other refused (`tests/every.tcyr` on all targets, and `tests/every.fcyr`, the twentieth fuzzer). The gate says when a call is missing there. At home all of them were tried: 6,176 calls with odd numbers, and 1,152 refused allocations.
- Suites for what no suite had reached: lumps of jelly under a plate (`tests/pressed.tcyr`), and a cut through a box with a thin hollow. All public functions are run now, and all but one of the others.
- `scripts/fresh.sh` tries what is committed in two fresh projects before a release, with a cache of its own. Such a trial had left its copy of 0.7.0 in cyrius's cache on the maintainer's machine, in place of the release.
- **[All calls on one page](docs/reference.md)**, written from the comments in the code.
- **[A security audit](docs/audit/2026-12-31-audit.md)**: what can come from a stranger, what was found, and what stays.

## [0.7.0] - 2026-12-31

In the engine. A flag in a world of kiran blows in pavan's wind, and a ball that is thrown into a sheet is stopped by it. For that bodies move now: whatever touches them goes along, and they are pushed back, by the laws of impact. Cloth and ropes can be seen and heard, and figures wear them.

A program from 0.6.0 goes on as it is: the public interface only grew. Worlds in which no body moves are worked out as before: all suites of 0.6.0 measure the same numbers.

**For kiran**: until a release of it has cloth, the files are in `engine/src/`, and [the guide](docs/guides/cloth-in-kiran.md) says how a game takes them.

### Added
- **Cloth and ropes in kiran** (`engine/`, [guide](docs/guides/cloth-in-kiran.md), [ADR 0042](docs/adr/0042-a-world-for-each-cloth.md)), a small project that takes kiran's released bundles as a game does. `KiranCloth` and `KiranRope` are components: they move with the steps of physics, meet impetus's bodies and push them back, and sleep when they hang still. A crate under a tarp rests, and a rope hangs as the formula of a chain says, within a millimetre.
- **On the screen**: as shapes that change on kiran's shelf, with the material of their entity and from both sides.
- **Clothes**: a cloth that belongs to a figure of ayatsuri's is sewn to the nearest bones and lies on all of them. A person of 21 bones who walks and runs in a cape had it on for 269 frames, and it was in none of them.
- **Sound**: what flutters is heard by garjan, as a flag, a cape, a sail or a tarp, louder and faster the livelier it is.
- **Words for levels**, `cloth` and `rope`, tried in a copy of kiran ([request](docs/development/kiran-cloth.md)).
- **Bodies that move** (`tawami_body_lead`, `tawami_body_put`, `tawami_body_stand`, `tawami_body_gone`, [ADR 0041](docs/adr/0041-a-body-sees-who-goes-along.md), [guide](docs/guides/bodies-that-move.md)). Floors, balls, capsules, discs and boxes are led about, and turn. What touches them goes along, rubs on them, and is pushed out of their way, however fast they are. Cloth, ropes, hair, solids and grains all know it. It is as exact as with bodies that stand still: a world whose bodies are led, and one that is carried the same way, end alike but for rounding.
- **Bodies that give way** (`tawami_body_gives`, `tawami_body_gave`, `TawamiGives`). A ball that is thrown into a sheet is caught by it. How a body moves is left to whoever moves it, such as impetus; tawami says what it was pushed with. Two that hit each other do so by the laws of impact, whatever they weigh, and win no energy.
- An example in which a [football is thrown into a sheet](docs/examples/thrown.cyr).
- `tests/moves.fcyr`, the nineteenth fuzzer: 30 random worlds in which bodies are led about, and as many free balls. 180 were run at home.

### Changed
- Of a carried world the same holds as before. Within it bodies can now move against each other, such as an arm against a body.
- A model that was refused its cloth or its solid says why, such as "a fold of the cloth is too tight for this thickness" (`katachi_error_about`). Its error is `KATACHI_ERR_REFUSED` now, where it was `KATACHI_ERR_PART`.
- **The libraries have their newest versions that go with cyrius 6.7.24**: katachi 0.9.0 (from 0.1.0), and hisab 3.6.2 with it, and dravya 2.2.1. `tawami_from_katachi` and its like use only calls of katachi's that are frozen. **A program that takes the second bundle needs katachi 0.9.0 now**, and its [guide](https://github.com/MacCracken/katachi/blob/main/docs/guides/moving-to-0.9.md) says what changed there.

### Fixed
- **The two layers of a cloth in a model could go through each other in a sharp fold**, by less than the thickness, as on the corners of the cloth that hangs from the stool. Such a point now looks as far in front of all its triangles as it can. The guide had named it as a limit since 0.1.0, and katachi 0.9.0 sees it. All other points are where they were.
- The documents said that the second bundle compiles without katachi. It hasn't since 0.4.0: every program that takes it lists hisab and katachi, also for `tawami_rest` alone. The command in `docs/examples/spring-back.cyr` left katachi out as well, and failed.

## [0.6.0] - 2026-12-30

Hair. A strand keeps the shape that it is made with, bends and twists as real hair does, and doesn't get longer. Three hundred of them are a head of hair that walks, turns and stands in the wind, with the body of a real ponytail that was measured, and takes about a millisecond for a frame with eight threads. Ten thousand hairs between them come as rows for whoever draws them.

A program from 0.5.0 goes on as it is: the public interface only grew. Worlds without hair move by the same digits as in 0.5.0, and as fast.

### Added
- **Hair, and other strands with a shape** (`tawami_strand`, `TawamiFibre`, `tawami_fibre_hair`, [ADR 0037](docs/adr/0037-a-strand-is-solved-whole.md), [guide](docs/guides/hair.md)). A strand keeps the shape that it is made with, every wave and curl: it bends, twists and springs back as a beam does, and doesn't get longer. A straight one sinks as the formula of a beam says, within 0.13 % with 20 links. Rods of silicone that were measured hang where they should, and begin to wind when theory says. A curl gets longer as a spring does. `tawami_fibre_hair` has the numbers of human hair. Hair with links of 1.75 cm wants five small steps in a frame, and `tawami_steps_wanted` says so for any other: with fewer a strand is too soft. Points of a strand are points like any others: they are held, led, pushed, touch bodies and sleep.
- `tawami_strand_tension`, `tawami_strand_side`, `tawami_strand_links` and `tawami_strands` say how hard a link pulls, to which side it looks, and how many there are.
- **A head of hair in one call** (`tawami_hair`, `tawami_hair_lead`, `tawami_hair_lead_each`, `tawami_hair_jump`, `tawami_hair_jump_each`, `tawami_hair_touches`, `tawami_hair_point`, `tawami_hair_strands`, `tawami_hair_links`). Its roots turn with the head, each strand leaves it as it grew and turns about itself with it. A head with 300 strands down to its shoulders turns by 90° in half a second: no link gets into the head or the neck, no strand is longer by more than 0.3 %, and its waves are back within 5 mm.
- **Hair among hair** (`tawami_hair_crowds`, [ADR 0039](docs/adr/0039-hair-among-hair-by-a-grid.md)). The strands of a head push each other apart where they crowd, slow each other down, and shelter each other from the wind. The pressure is one that was measured in a ponytail of 9,500 hairs, and with it one of 200 strands hangs as wide as the real one within a tenth, with no number adjusted. Hair that lies over a shoulder keeps its thickness, up to 1.3 cm. It is on for every head.
- **A world that is carried along** (`tawami_carry`, `tawami_jump`, [ADR 0038](docs/adr/0038-the-world-is-carried.md)). A figure walks, and its head and its neck stay where they are in its world, while hair, cloth and ropes feel how it speeds up, brakes and turns. That is exact: seen from outside, a rope, a cloth and hair move as they do when all that is held is led through a world at rest, within 0.04 µm.
- **The hairs that are drawn** (`tawami_hair_sow`, `tawami_hair_drawn`, `tawami_hair_drawn_points`, `TawamiStyle`, `tawami_hair_plain`, [ADR 0040](docs/adr/0040-hairs-that-are-drawn.md)). Ten thousand and more lie between the strands that move, evenly, and come as rows of f32 points with a breadth, for a graphics card. They may have small curls and stray ends, and gather into locks. A far head is drawn with fewer and broader ones, which are spread as well as all. At a parting none runs through the head. soorat can't draw them yet.
- Strands feel the wind and the air, by how broad they are (`broad` in `TawamiFibre`). A level one falls as fast as the formula says, to twelve digits.
- Three examples: a [head that walks](docs/examples/walk.cyr), [a lock of wavy hair](docs/examples/curl.cyr) that hangs, is tossed up, and has its waves back afterwards, and [what a graphics card gets](docs/examples/hairs.cyr) of a head.
- `tests/hair.fcyr`, the eighteenth fuzzer: 30 random heads among bodies and in the wind, that turn, walk and jump. Nobody gets into a body. 1,000 more were run at home.
- `tests/strand.fcyr`, the seventeenth fuzzer: 40 random worlds with strands, held, thrown, jerked and tied together. Nobody is lost or gets into a body, no energy is won, and threads and kernels change nothing. 1,600 more were run at home.
- Before it was built, six ways to move hair were tried side by side (`scripts/probes/hair/`).

### Performance
- 300 strands of 16 links on a head with a neck take 3.2 ms for a frame with one thread and 0.8 with eight, with the five small steps that they want. When the head walks and turns in the wind it is 3.6 and 1.0. With 32 links and the 18 small steps that these want it is 20 and 4.5. A fifth of it is that strands feel each other.
- 10,000 drawn hairs of 17 points take 2.2 ms with one thread and 0.45 with eight.
- Worlds without strands move by the same digits as in 0.5.0, and as fast: 420 random ones were compared.

## [0.5.0] - 2026-12-30

Sand and snow. Thousands of grains are poured, pile up as steeply as you say, slide, and come to exact rest. They lie on cloth, in bags and on jelly, and push what they lie on. Wet they stand as a wall, and light ones that stick are snow: loose when it falls, and packed where somebody stepped.

A program from 0.4.0 goes on as it is: the public interface only grew. **Take this version if your worlds have bodies**: it mends a rare crash that is in 0.2.0 to 0.4.0 (see *Fixed*). Worlds without sand move by the same digits as in 0.4.0: 128 random scenes were compared.

### Added
- **Sand** (`tawami_sand`, `TawamiSand`, `tawami_grain`, `tawami_grains`, `tawami_grain_radius`): thousands of grains that fall, pile up, slide and come to rest ([ADR 0035](docs/adr/0035-grains-are-points-of-this-library.md), [guide](docs/guides/sand.md)). Whoever makes it says how steep a heap of it stands, and it does, within some 5 %. A grain is a point like any other: it is thrown, held, moved, sleeps, and touches every body. So sand and snow are this library's now, and not pravash's. With `tawami_each_other` cloth, ropes and solids carry grains and are pushed by them, and nothing gets through.
- **Wet sand and snow** (`sticks` in `TawamiSand`): grains that have touched hold on to each other, by a strength in Pa ([ADR 0036](docs/adr/0036-what-has-touched-may-hold.md)). A block parts at what it was given, within 8 %. A wall stands as high as Mohr and Coulomb say. Light grains that stick fall as loose snow, and pack when they are pressed. `tawami_steps_wanted` says how many small steps it takes.
- Three examples: [heaps](docs/examples/sand.cyr) of three sands, a [hammock](docs/examples/hammock.cyr) with 340 g of gravel, and a [pail](docs/examples/pail.cyr) of sand that is turned out, wet and dry.
- `tests/sand.fcyr`, the sixteenth fuzzer: 40 random worlds of sand, cloth, ropes and jelly. Nobody is overlooked, sand gains no more energy than a hard hit echoes for one small step, and threads and kernels change nothing.

### Fixed
- **A world with bodies could crash, very rarely.** With eight bytes too few of memory behind the last contact, a kernel read past it. That is a crash when the block of memory ends exactly there and at the end of a page, which takes an unlucky number of points. Since 0.2.0 for points, and since 0.3.0 for solids.
- **Two solids on several threads could lose a bit.** The kernel for corners of solids wrote the word behind a contact back as it had been. When that belonged to the next solid, and another thread had changed it in just that moment, its change was lost. Nobody has seen it happen. Since 0.3.0.
- A rider whose place is exactly 0 had it as -0 without kernels, and as 0 with them.
- One suite wrote a number behind its list, and another asked for more riders than there are. Both went well by luck.

### Changed
- A point that is added and hangs on nobody no longer wakes those who sleep. Whatever is joined to something, and everything that changes the world, does as before.

### Performance
- What was there in 0.4.0 takes 0.7 % fewer instructions than then, over all scenes of the benchmark with one thread.
- **A single thick point no longer makes everybody look further.** The search went by the largest thickness in the world. With a few balls of 5 mm on a cloth with meshes of 1 cm it found 32,000 pairs, and finds 480 now. In worlds with such points how far two parts look also follows from how fast these two go, and what was found while something was very fast is looked for again once it is calm.
- Points that lie on a body are held four at a time. A heap of 8,000 grains spends 10 % of its time on the floor, where it was 22.
- 4,096 grains at rest take 5.3 ms for a frame of 20 small steps with one thread, and 2.2 with eight. When a block of them falls apart it is 13.7 and 5.8 in the mean, and asleep 0.01, on a quiet Ryzen 7 5800H.

## [0.4.0] - 2026-12-30

Dents and tears. Metal, paper, clay and wax stay bent when it was too much for them. Cloth tears along its threads, and solids break into pieces that touch, slide and come to rest. All of it goes by the numbers of a data sheet: yield strength, tensile strength, and what tearing takes.

A program from 0.3.0 goes on as it is: the public interface only grew, and nothing tears or stays bent unless it is told to. Two things to know. Some worlds move by other digits (see *Changed*). And once something has torn there are more points in the world than before, so ask `tawami_mesh` for the points of a cloth, and `tawami_rind_faces` for the surface of a solid.

### Added
- **Sheets that stay bent** (`tawami_sheet`, `TawamiSheet`, `tawami_sheet_fabric`): metal, paper and plastic, with a density, Young's modulus, Poisson's ratio, a thickness and a yield strength ([ADR 0031](docs/adr/0031-a-sheet-remembers-its-bends.md), [guide](docs/guides/sheets.md)). A sheet is a cloth in everything else. A strip of steel that is bent too far springs back as far as Gardiner's formula says, within half a per cent. A strip that is pulled too far
  stays longer by what the law says, and its volume stays the same.
- `tawami_lead` takes a held point to a place evenly within a frame, and not at once as `tawami_move` does. A cloth that sleeps wakes when it is led.
- `tawami_sheet_from_dravya` takes the numbers of a sheet from a material of dravya, in the second bundle. What is brittle always springs back.
- An example, [four strips of metal](docs/examples/spring-back.cyr) that are bent and let go.
- `tests/dent.fcyr`, the twelfth fuzzer: 49 random sheets that are thrown and crumpled. Nothing pulls harder than its law lets it, no energy is won, and threads change nothing.
- **Solids that keep a dent** (`tawami_solid_yields`): clay, wax, dough and soft metals, with a yield strength and how stiff they still are while they flow ([ADR 0032](docs/adr/0032-a-cube-takes-on-a-form.md), [guide](docs/guides/soft-solids.md#what-keeps-a-dent)). A block that is pressed to three times its limit is as high as the law says within 4 in 10,000, with the weight on it and without. A bar four cubes thick that is bent too far keeps what it should within 1 %.
- `tawami_solid_flowed` says how much a solid has flowed, for a game that wants to tell a scratch from a wreck.
- An example, [three lumps](docs/examples/clay.cyr) of jelly, clay and soft clay that fall from a metre.
- Four kernels for cubes with forms of their own. Without them a ball of clay takes five times as long.
- **Cloth that tears** (`tawami_tears`, `TawamiStrength`) along its threads, with the numbers of a data sheet: how hard a strip is pulled when it breaks, how much longer it is then, and the force of the trouser test ([ADR 0033](docs/adr/0033-a-tear-goes-by-energy.md), [guide](docs/guides/tearing.md)). A whole cloth parts by strength, and a tear goes on by the energy that the cloth gives away. In the trouser test the pull rises to 1.08 times the force asked for, and a sheet with a slit tears within 4 % of where another calculation says. Torn cloths touch, sleep, rest, feel the wind and become models as whole ones do.
- `tawami_cut` cuts a cloth with scissors, `tawami_torn` says how often it has torn, and `tawami_mesh` which points a mesh has now.
- An example, a [strip of canvas](docs/examples/canvas.cyr) that carries 800 kg, and 90 with a cut of 4 cm.
- `tests/tear.fcyr`, the fourteenth fuzzer: 48 random worlds with cloth that is jerked, cut, blown at and thrown. Nothing passes through anything, no energy is won, motion stays, and threads and kernels change nothing.
- `tests/clay.fcyr`, the thirteenth fuzzer: 40 random worlds with lumps that yield, are thrown and hit each other. No energy is won, motion stays, and threads and kernels change nothing.
- **Solids that break** (`tawami_solid_tears`) between their cubes, by two numbers: the strength, and how many joules a square metre of tearing takes ([ADR 0034](docs/adr/0034-a-solid-tears-between-its-cubes.md), [guide](docs/guides/tearing.md#solids-that-break)). Strips of rubber begin to tear within 4 % of the energy that was asked for, a sheet with a slit within 5 % of the length that the formula of fracture mechanics gives, and a bar without a flaw within 0.5 % of where its law has that stress. Pieces fall, slide on each other as Coulomb says, and come to rest.
- `tawami_rind_corners`, `tawami_rind_triangles`, `tawami_rind_places`, `tawami_rind_homes` and `tawami_rind_faces` say what there is to draw of such a solid, with all that was laid open. The surface stays closed, but for gaps too small to see in some shapes. `tawami_rind_to_katachi` makes a part of a model from it, with a material of its own for what was within.
- `tawami_solid_cut` cuts a solid with a triangular blade, and `tawami_solid_torn` says at how many places it has parted.
- An example, a [slab of cheese](docs/examples/cheese.cyr) that carries 5 kg, and 1.5 with a cut of 1 cm.
- `tests/rift.fcyr`, the fifteenth fuzzer: 30 random worlds with solids that are flung, jerked and cut until they break. Nothing passes through anything, no piece gets into a body, no energy is won, motion stays, and threads and kernels change nothing. A thousand more worlds were run at home.

### Fixed
- **A lump that hits something hard no longer blows up for a moment.** In 0.3.0 one or two of 1,000 lumps that hit a floor with 3 to 8 m/s did, as corners of their lattice weighed next to nothing beside others. Now no point weighs less than a fiftieth of one within the solid, and of 2,000 lumps none does.
- **A cube that is turned inside out no longer throws its points.** In 0.3.0 it could, when a solid fell hard on something narrow: in the case that is now a test, by 1.5 m in a small step ([note 022](docs/architecture/022-what-has-just-parted-isnt-apart.md)).
- **A block that falls across a long bar no longer hangs in the air.** A face beside the bar was taken to be as deep in it as the bar is long, so the block stopped again and again. A solid that stopped so hard also began the next small step with that blow.
- **What can't be moved apart no longer stops dead.** Where things push each other to and fro, as in a tight fold, they stopped where they were. Now they go on together for that small step, with the motion that they have together.
- Two parts that are less than a millionth of a metre apart could be taken for passing through each other by rounding alone.
- **Lumps come all the way to rest.** On the middle one of 48 random lumps on a floor a force of 6e-4 of its weight was left. It is 2e-13 now.

### Changed
- **Worlds in which things touch each other move by other digits than in 0.3.0** where something had to be kept from passing through something else. All pairs that break that rule are found first, on all threads, and then put right. And whether two parts have another way past each other is asked by the hull of what lies between them, which gives the same answers in a quarter of the time.
- **Solids whose surface cuts through cubes move by other digits than in 0.3.0**, for the same reason. Their weight and its middle are still those of the shape. The products that tell how they turn about a slanted axis are off by up to 0.6 %. Boxes, cloths and ropes move as they did.

### Performance
A frame of 20 small steps in ms, on a quiet Ryzen 7 5800H. What was there in 0.3.0 takes 0.8 % longer than then in the mean of 30 scenes, measured by turns, and 3 % at most where something moves.

| | 1 thread | 8 |
|---|---|---|
| a sheet of copper of 1,024 points | 14.0 | 2.2 |
| a ball of clay of 300 cubes, on a floor | 6.1 | 3.2 |
| the same in the frames in which it hits the floor | 14.4 | |
| a cloth of 1,024 points that could tear | 1.7 | 0.7 |
| the same, which never tears | 1.3 | |
| the same, while a corner is pulled away and it tears | 2.0 | |
| a block of 1,000 cubes that could break | 4.1 | 1.0 |
| the same, which never breaks | 2.7 | 0.7 |
| a block of 125 cubes that has broken on a bar, its pieces on each other | 57 | 51 |

Pieces that lie on each other are the slow case: with 1,000 cubes in hundreds of pieces a frame takes seconds.

## [0.3.0] - 2026-12-29

Soft solids: jelly, foam and rubber in any closed shape, with the numbers of real materials. They fall, swing, rest, and touch bodies, cloth, ropes and each other. And threads and faces of cloth no longer dip into a body.

A program from 0.2.0 goes on as it is. Two things to know: some worlds move by other digits (see *Changed*), and in a world with solids `tawami_points` also counts the corners that ride between the points of a lattice, so go through a solid by `tawami_solid_points`.

### Fixed
- **Threads and faces get no deeper than 0.01 mm into a body, at any speed** ([ADR 0027](docs/adr/0027-nothing-dips-in.md)). In 14 of 1,706 random worlds the middle of a fast thread, or of a face, was 0.1 to 2.5 mm deep, over an edge or between two bodies, for two frames on the average. In 0.1.0 as well. Now everybody is looked at again at the end of a small step, and what has dipped in comes out before the next one.

### Changed
- **Some worlds move by other digits than in 0.2.0**: those in which something dipped into a body, and those in which what keeps things from passing through each other judges otherwise (the next two points).
- **What keeps things from passing through each other raises fewer false alarms.** Two parts are clear when any direction separates them, and not only the one from the beginning of the small step, or when one does so for each half of the step, or a part of a half. Before, a corner that slid quickly over a side was pushed back now and then. Of 96 cloths that fell on a table and on themselves the middle one is left as calm as before, but 12 instead of 7 have more than 5 mN of force left; that may be chance ([state](docs/development/state.md)).
- What gets into a body because it was kept from passing through something else, and doesn't come out in five turns, stays where it was in that small step.
- A frame takes 4 to 13 % longer with one thread where cloth lies on something, for that look at the end of each small step. With eight threads the cloth that falls over a table and touches itself takes 3.6 ms, as before.
- **CI has a machine for each platform and each kind of check**, all at the same time: sources, x86_64, checked arrays, no AVX2, fuzzers, aarch64 and Windows, and a last one that compares what they measured. The suites for aarch64 run on a real processor there, and no longer in qemu. A release looks first whether CI has passed its commit, and doesn't test it a second time.
- `tests/room.cyr`, a small room with everything in it, takes each of the 82 kernels, and shows on an emulated processor without AVX2 that none runs there and the same comes out. It takes the place of four examples, which knew nothing of solids and took four times as long.
- `scripts/gates.sh` knows these sections by name (`bash scripts/gates.sh aarch64`). At home all of them share as many places as there are processors, and what a section needs and doesn't find is a failure on GitHub.

### Added
- **Soft solids** (`tawami_solid`, `TawamiShape`, `tawami_solid_put`, `tawami_solid_surface`, `tawami_solid_points`, `tawami_solid_corners`, `tawami_solid_volume`): a lattice of cubes in any closed shape, whose points have the shape's mass in the right places, and the shape's surface, which goes along with them. What is filled of a cube that the surface cuts through is
  exact. Cubes and not tetrahedra, as a bar of rubber that is two cubes thick then bends within 1 % of the right answer ([ADR 0028](docs/adr/0028-cubes-not-tetrahedra.md)). They fall, swing and come to rest ([guide](docs/guides/soft-solids.md)).
- **Rubber's law** holds them together ([ADR 0029](docs/adr/0029-rubbers-law-cube-by-cube.md)), with three numbers in SI units (`TawamiStuff`: density, Young's modulus, Poisson's ratio), from foam to rubber that keeps its volume. A block that is pulled or pressed needs the force of the formula within 2e-5, a bar that sticks out rests within 1e-10 m of a second calculation, and what is
  crushed or inside out finds its form again. `tawami_settle` and `tawami_unrest` have solids too, `tawami_steps_wanted` says how many small steps they want ([note 017](docs/architecture/017-few-steps-make-a-solid-soft.md)), they sleep with what hangs on them, and they have the same bits with any number of threads.
- `tawami_from_dravya` takes these numbers from a material of [dravya](https://github.com/MacCracken/dravya), each of which has its source. In the second bundle, which compiles without dravya as well. dravya 2.2.0 is an optional dependency for a suite and an example.
- **Solids touch**: bodies from the beginning, and cloths, ropes, each other and themselves once `tawami_each_other` is on ([ADR 0030](docs/adr/0030-a-solid-touches-with-its-surface.md)). What touches is the shape's own surface, cut as finely as the cubes, and its corners ride between the points of the lattice. They rub, stick, stand on each other, lie in a cloth, sleep and wake. A block slides on a slope as Coulomb's law says to nine digits, a stone
  to six, and a block on another one to five; a tower of three is as high as the law says within 1e-11 m, and a ball between two plates needs Hertz's force within 2 % where three cubes carry it. `tawami_solid_thick` keeps a solid at a distance. `tawami_rest` brings a cloth to rest that lies on a solid.
- An example, a [ball in a vice](docs/examples/vice.cyr), beside Hertz's formula.
- `tests/bumps.fcyr`, the eleventh fuzzer: 24 random worlds in which solids are thrown at each other, at bodies and at cloths. A second program looks in every small step whether anything has passed through anything.
- An example, a [cord of rubber](docs/examples/rubber.cyr) that carries twenty kilograms, as a model. It is as long as the textbook says within 2 µm in 47 mm.
- Three kernels for cubes, and two for the corners that ride in them, in `src/more.cyr`. A block of 1,000 cubes takes 3.0 ms for a frame of 20 small steps with one thread and 0.9 with eight; without kernels it is 41.
- `tawami_from_katachi` makes a solid of a part of a model, and `tawami_into_katachi` gives the part the form that the solid has now. Its faces, colors and textures stay. In the second bundle.
- The errors `TAWAMI_ERR_SHAPE`, `TAWAMI_ERR_SOLID` and `TAWAMI_ERR_STUFF`.
- `tests/dips.tcyr`: threads and faces that are flung at a box, a ball, a disc and into a gap, and how deep they get, by plain formulas.

### Performance
A frame of 20 small steps with solids, in ms, on a Ryzen 7 5800H while half of its 16 hardware threads had other work. A quiet machine is quicker.

| | 1 thread | 8 |
|---|---|---|
| a block of 1,000 cubes, in the air | 3.7 | 1.2 |
| the same, on a floor | 4.2 | 1.6 |
| a ball of 300 cubes on a floor | 3.7 | |
| two such balls, one falling over the other | 24 | 7.6 |
| a cloth of 16 × 16 points over such a ball | 15 | |

That solids touch costs cloth next to nothing: five cloths that fall on a table and on themselves need 2 % more instructions than before it, and to bring one to its exact rest takes 0.5 % more. What the look at the end of each small step costs is under *Changed*.

## [0.2.0] - 2026-12-29

Real fabrics, wind, several threads, and sleep. The goal for this release was a frame of 1,024 points in 4 ms with eight threads, contact included. It takes 0.4 to 0.6 ms in the air, 1.9 on a body, and 3.2 to 3.7 where the cloth touches itself as well.

### Added
- **Measured fabrics** (`tawami_fabric`, `tawami_fabric_thick`, `tawami_fabric_text`, `tawami_fabrics`): nine woven ones, from a polyester of 84 g/m² to one of 367, with mass, stretch along both threads, shear, bending and thickness ([guide](docs/guides/fabrics.md)). All are from one paper under CC BY 4.0, Petrak and others,
  [Materials 14(21), 2021](https://doi.org/10.3390/ma14216259). Which of its two instruments each number is from, and which two are misprints, is in [ADR 0025](docs/adr/0025-each-number-from-the-right-instrument.md). Put through the cantilever test, a pull and a shear, a cloth of each gives back what was measured.
- **The first comparison with real cloth**: all nine in a drape tester (`programs/drape.cyr`), beside the coefficients that the paper measured. They are off by 0.05 in the mean, where the fabrics reach from 0.22 to 0.65, and by 0.16 at worst ([note 015](docs/architecture/015-how-far-a-drape-can-be-foretold.md)).
- **Kernels**: the hottest loops do four things at a time, in machine code for x86-64 with AVX2, and give the same bits as the loops in Cyrius, which run everywhere else ([ADR 0026](docs/adr/0026-four-at-a-time-in-machine-code.md)). `scripts/fours.py` writes them from a form that can be read. See *Performance*.
- **What doesn't move costs nothing** (`tawami_sleep`, `tawami_asleep`): what has stayed within a millimetre, or as much as you say, for a second falls asleep with all that hangs on it and touches it. It wakes when something touches it, or something is done to it or to the world ([ADR 0023](docs/adr/0023-what-touches-sleeps-together.md)). A frame of 1,024 points on a floor takes
  2.9 ms awake and 0.003 asleep. Nothing sleeps unless you ask for it.
- **`tawami_rest` works on several threads**, and faster on one ([ADR 0022](docs/adr/0022-packs-for-the-last-calculation.md)). Its decomposition goes in packs along a tree, four numbers at a time where the processor has AVX2. See *Performance*.
- **Wind, and air** (`tawami_air`, `tawami_wind`, `tawami_wind_at`, `tawami_still_air`): the air presses on every face as on a flat plate at that angle, by Hoerner's law, and on every rope as on a cylinder, and rubs along both ([ADR 0021](docs/adr/0021-the-air-meets-plates.md)). Still air slows what falls. The wind may be another one at each height, and
  [pavan](https://github.com/MacCracken/pavan) has it over grass, towns and the sea ([guide](docs/guides/wind.md)). `tawami_unrest` counts the wind, and `tawami_rest` finds the resting place in it. Without `tawami_air` there is none, and nothing changes.
- An example, a [flag](docs/examples/flag.cyr) in pavan's wind. pavan 2.1.1 is an optional dependency for it and for a suite; no bundle needs it.
- **Several threads** (`tawami_threads`): a world is worked on by as many as you say, from 1 to 64, and what comes out has the same bits for any number ([ADR 0019](docs/adr/0019-a-crew-that-waits-for-tasks.md)). Springs and what is bent are cut into strips and seams, for a mesh of any shape and numbering
  ([ADR 0006](docs/adr/0006-strips-for-threads.md)), and contacts are done in rounds in which no two share a point ([ADR 0020](docs/adr/0020-contacts-in-rounds.md)). A world begins with one thread, and its threads end with `tawami_drop`.
- `tests/threads.tcyr`: every task is done once, nothing that is done at once has a point in common, and four scenes agree in every word with 1, 2, 4, 8 and changing threads. The fuzzers move each random world a second time by several threads.

### Changed
- The example with the napkin takes a measured fabric, a twill of cotton.
- **A world of more than some 190 points of cloth, or with contacts of threads and faces, moves by other digits than in 0.1.0**, because its rules are worked through in another order. Its mistakes are the same: all suites hold against the same formulas. Worlds that are smaller and touch at points only, or not at all, keep their bits.
- **Another search for what is near** (`src/tiles.cyr`, `src/search.cyr`): everything is cut into tiles, and these say who has to ask whom. In a smooth stretch of cloth nobody does, and a search lasts until tiles near each other have moved against each other, whatever the rest does ([ADR 0024](docs/adr/0024-tiles-say-who-is-near.md)). A falling cloth that touches
  itself needs a third fewer instructions for it than with the grid that was there before.
- The bundles need `thread` and `simd` from the standard library. `cyrius deps` brings them along.
- `tawami_rest`: a place of a thread or face beside a prop is never deeper in a body than a ten-thousandth of a millimetre. It was up to 0.00002 mm before, and nothing said how deep it may be.
- The fuzzers' bodies: every second one stands upright now, where many numbers are exactly 0. It showed that threads and faces don't always stay within a tenth of a millimetre, as the tests of 0.1.0 said: the middle of a long, fast thread over an edge or between two bodies was 0.1 to 1.8 mm deep for some frames in 5 of 623 random worlds. 0.1.0 does the same. Points always stay outside.
- The knot in `tests/knot.tcyr` that has to keep its 3 mm is pulled a little less tight. As it was, 0.1.0 leaves 6 of 24 such knots pressed flat, and the new order 5 ([note 013](docs/architecture/013-one-knot-says-nothing.md)). None goes through itself.

### Performance
The middle frame of a run, on a quiet machine with a Ryzen 7 5800H, which has eight cores and AVX2. What one thread gains comes from kernels, tighter loops and the new search. Without AVX2, and on aarch64, one thread takes some four to five times as long as here.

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

`tawami_rest`, with 4 to 10 of the 16 hardware threads busy with other work:

| | Before | 1 thread | 8 |
|---|---|---|---|
| the stiffness and its decomposition, 33 × 33 points, ms | 50 | 27 | 6.3 |
| the same, 45 × 45 points | 126 | 59 | 15.7 |
| 33 × 33 points in wrinkles, held at two corners, to rest, s | 2.6 | 1.1 | 0.36 |

## [0.1.0] - 2026-12-29

The first release: a cloth that is right. Cloth, rope and chains move, touch simple bodies and each other, and come to rest where statics says they should. A cloth at rest becomes a part of a katachi model.

### Added
- The repository, from `cyrius init`, on cyrius 6.7.24.
- **Points, springs and ropes** in a world with gravity and drag (`tawami_point`, `tawami_spring`, `tawami_rope`), moved by many small steps (`tawami_frame`). A spring
  may be a rod that doesn't give way at all.
- **Settling** (`tawami_settle`): a world comes to rest exactly, because its springs learn what they have to hold ([ADR 0011](docs/adr/0011-springs-learn.md)). A hanging tape, chains
  and nets end within 1e-10 m of their formulas and of a second calculation. `tawami_unrest` says how much force is left.
- **Bending** (`tawami_bend`, `tawami_stiffen`): ropes and threads with the E·I of a beam. It is a distance and not an angle, so it doesn't work against the springs
  ([ADR 0012](docs/adr/0012-bending-is-a-distance.md)).
- **Cloth** (`tawami_cloth`, `TawamiFabric`): a piece of fabric with its mass, stretch along both threads, shear and bending in SI units. It stretches, bends and twists as the formulas for a
  strip, a beam and a plate say.
- **The exact resting place** (`tawami_rest`, in the second bundle, `dist/tawami-model.cyr`): Newton's method takes a world that has settled a little to where no force is left, 1e-13 N on a cloth, also with rods,
  very stiff strips and wrinkles, and never to a place where it would only balance ([ADR 0010](docs/adr/0010-the-resting-place.md)). It has a sparse solver of its own ([ADR 0013](docs/adr/0013-a-solver-of-its-own.md)).
  It works for what lies on bodies and on itself as well, with rubbing ([ADR 0018](docs/adr/0018-props.md)): most cloths get there, `tawami_rest` says how much force is left on the others, and no world comes out worse than it went in.
- **Bodies to touch** (`tawami_floor`, `tawami_ball`, `tawami_capsule`, `tawami_disc`, `tawami_box`), with rubbing. A point that is outside stays outside, however fast it is, contact adds no energy, and what is held doesn't creep
  ([ADR 0014](docs/adr/0014-contact-is-a-plane.md)). `tawami_thick` lets a cloth or a rope keep half its thickness away, and `tawami_pressure` says what a body carries.
- **Threads and faces touch, too** (`tawami_thread`, `tawami_face`; ropes and cloths have theirs from the start): the surface of a cloth stays out of a table's edge or a box's corner, not only its points
  ([ADR 0015](docs/adr/0015-threads-and-faces-are-held.md)).
- **Cloth on cloth** (`tawami_each_other`): cloths and ropes touch themselves and each other, with their thickness and rubbing, and nothing passes through anything, at any speed ([ADR 0017](docs/adr/0017-cloth-on-cloth.md)). Folds, heaps, stacks and
  knots come to rest.
- **A cloth in a model** (`tawami_to_katachi`, in the second bundle): a part of a [katachi](https://github.com/MacCracken/katachi) model with the triangles that touch, seen from both sides, or as thick as the fabric is, with a rim.
  Its texture follows the threads. A layer is never nearer to a body than its cloth ([ADR 0016](docs/adr/0016-a-cloth-in-a-model.md)). katachi 0.1.0 is an optional dependency, which a game never gets.
- **Whether there are enough small steps**: `tawami_steps_wanted` says how many it takes for a mistake of, say, 1 %, and `tawami_too_long` how much too long the worst spring was. A tight string that has learned its pull needs a number of its own ([note 011](docs/architecture/011-a-known-force-can-build-up.md)), which is in it.
- `tawami_energy`, `tawami_tension` and the readers of places, speeds and time.
- `scripts/gates.sh`: every check, on three targets, with the same numbers to the last digit on all of them. CI runs it.
- Seven examples: a [chain](docs/examples/chain.cyr) between two hooks, a [cloth](docs/examples/cloth.cyr) that hangs and then swings, one at its [exact place](docs/examples/rest.cyr), one on a [round table](docs/examples/table.cyr), that one as a [model](docs/examples/model.cyr), with a [guide](docs/guides/a-cloth-in-a-model.md), a [napkin](docs/examples/napkin.cyr) on a tablecloth, and katachi's [stool](docs/examples/stool.cyr) with a cloth on it.
- The [plan](docs/development/plan.md), the [roadmap](docs/development/roadmap.md) to 1.0.0, eighteen [decisions](docs/adr/README.md) and twelve
  [notes](docs/architecture/README.md) on what the code has to respect.
- `scripts/probes`: the programs that answered the four questions of M0. They are no part of the library.
