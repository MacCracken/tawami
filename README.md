# tawami

**tawami** (撓み, Japanese: how far something gives way under a load) is a [Cyrius](https://github.com/MacCracken/cyrius) library that moves things which bend,
stretch, dent and tear: cloth and rope, rubber and other soft solids, the sand and snow that lie on them, and hair, with the numbers of real materials.

> **Status: 0.8.0, hardened.** Ropes, chains and cloths move, bend, lie on simple bodies, rub, don't go through each other, and come to rest where statics says they should. Nine fabrics have measured numbers, the wind blows, several threads share the work, and what lies still sleeps. Jelly, foam and rubber fill any closed shape, and touch all of it and each other. Metal, paper and clay stay bent, cloth tears and solids break. A
> cloth of 1,024 points takes 0.4 to 2 ms for a frame with eight threads, and 3 to 4 where it touches itself ([speed](docs/development/state.md#speed)). Thousands of grains are sand that stands as steeply as you say, or snow, and lie on all of that. A head of hair moves as real hair does, and comes with the ten thousand hairs that are drawn. Bodies move and are pushed back, and with that cloth is ready for the engine [kiran](docs/guides/cloth-in-kiran.md): flags, tarps, nets and capes. What a stranger's numbers can do was [looked at](docs/audit/2026-12-31-audit.md). Names may change once more with 0.9.0, and not after that ([roadmap](docs/development/roadmap.md)).

![A checked cloth on a stool, from six sides](docs/images/stool-cloth.png)

*A cloth of 90 cm and 162 g that fell on a stool, as a [katachi](https://github.com/MacCracken/katachi) model. The seat carries 1.5892 N, which is its weight, and nothing of the seat pokes through, though the cloth has a point only every
2 cm. The checks run along its threads.*

![A checked cloth that lies on the floor in folds, from six sides](docs/images/cloth-on-the-floor.png)

*A cloth of 44 cm that was dropped on its corner. It lies on itself, 2 mm apart, and never went through itself on the way.*

![A blue cloth that hangs from two corners, from six sides](docs/images/hung-cloth.png)

*A cloth of 90 cm and 122 g that hangs from two corners, 66 cm apart. 45 × 45 points, at rest within a ten-millionth of a newton. Drawn by katachi's viewer.*

## In your project

In `cyrius.cyml`, then `cyrius deps`:

```toml
[deps.tawami]
git = "https://github.com/MacCracken/tawami.git"
tag = "0.8.0"
modules = ["dist/tawami.cyr"]           # or dist/tawami-model.cyr, see below
```

It needs cyrius 6.7.24 and nothing else. In the program: `include "lib/tawami.cyr"`.

## A chain between two hooks

```cyrius
var w: TawamiWorld;
tawami_init(&w);
var first = tawami_rope(&w, &from, &to, 30, 0.3, 100000.0);     # 30 links, 300 g, hardly stretches
tawami_hold(&w, first);
tawami_hold(&w, first + 30);
tawami_settle(&w, 20.0);                                        # seconds
var pull: f64 = tawami_tension(&w, 0);                          # newtons
```

The [whole program](docs/examples/chain.cyr) prints how deep the chain hangs. It agrees with the laws of statics in every digit it shows. A [second one](docs/examples/cloth.cyr) hangs up a
cloth, lets one corner go, and asks how many small steps that takes. A [third](docs/examples/rest.cyr) is for models: it finds the exact place of a cloth in wrinkles. A [fourth](docs/examples/table.cyr) drops a
cloth on a round table, and a [fifth](docs/examples/model.cyr) makes a model of that ([guide](docs/guides/a-cloth-in-a-model.md)). In a [sixth](docs/examples/napkin.cyr) a napkin falls on a tablecloth, the [seventh](docs/examples/stool.cyr) is the stool above, with a coarser cloth, in the [eighth](docs/examples/flag.cyr) a flag hangs in a breeze and flies in a wind, in the [ninth](docs/examples/rubber.cyr) a cord of rubber carries twenty kilograms, in the [tenth](docs/examples/vice.cyr) a ball of jelly is in a vice, the [eleventh](docs/examples/spring-back.cyr) bends four strips of metal and lets them go, in the [twelfth](docs/examples/clay.cyr) lumps of jelly and clay fall from a metre, in the [thirteenth](docs/examples/canvas.cyr) a strip of canvas carries a weight until it tears, and in the [fourteenth](docs/examples/cheese.cyr) a slab of cheese does.

## Fabrics

```cyrius
var f: TawamiFabric;
tawami_fabric(TAWAMI_WOOL_162, &f);                             # wool, plain weave, 162 g/m²
var cloth = tawami_cloth(&w, &corner, &side, &down, 40, 40, &f);
```

Nine woven fabrics have what a laboratory measured: mass, stretch, shear, bending and thickness ([guide](docs/guides/fabrics.md)). The same paper says how each of them hangs in a drape tester. The library was put through that, too: of the ring that hangs down, 0.22 to 0.65 stays in shadow with the real ones, and the simulated ones are off by 0.05 in the
mean ([note 015](docs/architecture/015-how-far-a-drape-can-be-foretold.md)).

The numbers are from Petrak, Mahnić Naglić, Rogale and Geršak, [Materials 14(21), 2021, 6259](https://doi.org/10.3390/ma14216259), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with their units changed and two misprints mended ([ADR 0025](docs/adr/0025-each-number-from-the-right-instrument.md)).

## Wind

```cyrius
var air: TawamiAir;
tawami_still_air(&air);                                         # that of sea level: it slows what falls
air.x = 10.0;                                                   # m/s
tawami_air(&w, &air);
```

![A red flag in a wind, from six sides](docs/images/flag.png)

*A flag of 90 × 60 cm in a wind of 10 m/s, taken after four seconds. Each triangle is pushed as a flat plate at that angle is. The wind and the density of the air come from [pavan](https://github.com/MacCracken/pavan) ([guide](docs/guides/wind.md)).*

## Bodies that move

```cyrius
tawami_body_lead(&w, ball, &at, &turn);                         # before each frame: where it will be
tawami_body_gives(&w, ball, &gives);                            # what it weighs, so that it is pushed back
tawami_frame(&w);
tawami_body_gave(&w, ball, &got);                               # what it was pushed with
```

Balls, boxes and the like can be led about ([guide](docs/guides/bodies-that-move.md)). What touches them goes along, rubs on them and is pushed out of their way, and nothing gets past them, however fast they are. One that gives way is pushed back, by the laws of impact: a football is [caught by a sheet](docs/examples/thrown.cyr). How a body moves is left to whoever moves it, such as [impetus](https://github.com/MacCracken/impetus).

## In kiran

![A flag in the wind, a ball in a sheet, a line between two poles and a tarp on a crate](docs/images/in-kiran.png)

*A world of [kiran](https://github.com/MacCracken/kiran), drawn by it. The flag flies in pavan's wind of 9 m/s, and the ball came with 7 m/s.*

`KiranCloth` and `KiranRope` are components for entities ([guide](docs/guides/cloth-in-kiran.md)). They meet the bodies of impetus and push them back, sleep when they hang still, are worn by figures of [ayatsuri](https://github.com/MacCracken/ayatsuri), and are seen and heard. Until kiran has them, they are in `engine/`.

## Soft solids

```cyrius
var stuff: TawamiStuff;                                         # like jelly
stuff.density = 1000.0;                                         # kg/m³
stuff.young = 50000.0;                                          # Pa
stuff.poisson = 0.45;
var solid = tawami_solid(&w, &shape, 0.025, &stuff);            # any closed shape, filled with cubes of 2.5 cm
tawami_frame(&w);
tawami_solid_surface(&w, solid, &places);                       # where the corners of the shape are now
```

They fall, swing and come to rest, lie on bodies, on cloths and on each other, and rub ([guide](docs/guides/soft-solids.md)). A block slides on a slope as Coulomb's law says to nine digits, and a ball in a vice needs Hertz's force within 2 % ([ADR 0030](docs/adr/0030-a-solid-touches-with-its-surface.md)). What rubber and other stuffs are like comes from [dravya](https://github.com/MacCracken/dravya). A block that is pulled, pressed or hangs is as long as the formulas say ([ADR 0029](docs/adr/0029-rubbers-law-cube-by-cube.md)).

Clay, wax and soft metals keep a dent: `tawami_solid_yields(&w, solid, 20000.0, 0.0)` says from which stress on, in Pa ([ADR 0032](docs/adr/0032-a-cube-takes-on-a-form.md)).

## Sheets

```cyrius
var metal: DravyaMaterial;
dravya_material_copper(&metal);
var s: TawamiSheet;
var bad = tawami_sheet_from_dravya(&s, &metal, 0.0002);         # copper, 0.2 mm thick
var sheet = tawami_sheet(&w, &corner, &side, &down, 30, 20, &s);
```

Metal, paper and plastic spring back while they are bent a little, and stay bent when it was too much ([guide](docs/guides/sheets.md)). A strip of steel that is bent around a metre keeps 31 % of that, as the formula of the textbooks says ([ADR 0031](docs/adr/0031-a-sheet-remembers-its-bends.md)).

## Tears

```cyrius
var strength: TawamiStrength;
strength.along = 20000.0;                                       # N/m: how hard a strip is pulled when it breaks
strength.longer_along = 0.15;                                   # and how much longer it is then
strength.tear_along = 30.0;                                     # N, in the trouser test
...                                                             # and the same across
tawami_tears(&w, cloth, &strength);
```

Cloth parts along its threads where it is pulled too hard, and a tear goes on with less, as in your hands ([guide](docs/guides/tearing.md)). A strip of canvas of 40 cm carries 800 kg when it is whole, and 90 with a cut of 4 cm ([ADR 0033](docs/adr/0033-a-tear-goes-by-energy.md)). `tawami_cut` is a pair of scissors.

Solids break between their cubes: `tawami_solid_tears(&w, solid, &shape, 40000.0, 15.0)` has their strength in Pa, and what a square metre of tearing takes in J ([ADR 0034](docs/adr/0034-a-solid-tears-between-its-cubes.md)). What was within shows, touches, and can have a material of its own.

## Sand and snow

```cyrius
var s: TawamiSand;
s.radius = 0.002;                                               # m
s.uneven = 0.1;                                                 # some up to a tenth larger or smaller
s.density = 2650.0;                                             # kg/m³
s.slope = 0.65;                                                 # how steep a heap of it stands
s.sticks = 0.0;                                                 # Pa: some hundreds for wet sand, and for snow
var kind = tawami_sand(&w, &s);
tawami_grain(&w, kind, x, y, z);                                # as often as you like
```

Thousands of grains fall, pile up and come to rest ([guide](docs/guides/sand.md)). You say how steep a heap stands, and it does, within some 5 %. The walls of a bin carry most of what is in it, as Janssen measured in 1895 ([note 023](docs/architecture/023-what-makes-a-heap-stand.md)). It lies on cloth and jelly, too: a [hammock](docs/examples/hammock.cyr) of 26 g holds 340 g of gravel. Wet sand stands as a wall as high as it may, and snow falls loosely and packs under a foot ([ADR 0036](docs/adr/0036-what-has-touched-may-hold.md)).

## Hair

```cyrius
var lock: TawamiFibre;
tawami_fibre_hair(&lock, 333.0);                                # 333 hairs that move as one
var hair = tawami_hair(&w, places, 300, 16, &lock, 0.001);      # 300 of them on a head, with their waves
tawami_carry(&w, &at, &turn);                                   # before each frame: where the figure will be
```

A strand has a shape of its own, and comes back to it: it bends and twists as a beam does, and hardly stretches ([guide](docs/guides/hair.md)). Rods of silicone that were measured hang as they should, within a millimetre of 20 cm with 20 links, and begin to wind when theory says ([ADR 0037](docs/adr/0037-a-strand-is-solved-whole.md)). The head [walks](docs/examples/walk.cyr), turns and stops, and its hair feels it exactly as if it were led through a world at rest ([ADR 0038](docs/adr/0038-the-world-is-carried.md)). Where strands crowd they push each other apart as in a real ponytail that was measured, and shelter each other from the wind ([ADR 0039](docs/adr/0039-hair-among-hair-by-a-grid.md)). 300 strands take 0.8 to 1.0 ms for a frame with eight threads. Between them lie 10,000 hairs and more that are drawn, which takes half a millisecond ([ADR 0040](docs/adr/0040-hairs-that-are-drawn.md)).

![Six heads of hair: standing, walking, turning, in the wind, wavy, and with small curls](docs/images/hair.png)

*300 strands that are moved, and 10,000 to 12,000 hairs between them: standing, walking at 2 m/s, after a turn by 90° in a third of a second, in a wind of 5.4 m/s, wavy, and with small curls. Drawn by [a small program](scripts/probes/hair/picture.cpp), as nobody else can yet.*

## Sleep

```cyrius
tawami_sleep(&w, 0.001);                                        # what stays within a millimetre for a second
```

From then on what lies or hangs still costs nothing, until something touches it or is done to it. `tawami_asleep` tells which points sleep, so a program can leave their picture alone, too.

## Several threads

```cyrius
tawami_threads(&w, 8);                                          # from now on, until tawami_drop
```

What comes out has the same bits as with one, so a game can choose by the machine it runs on. Take no more than there are cores free: a thread that loses its core holds up the others. For fewer than some two hundred points more
threads bring nothing. How fast it is stands in [state.md](docs/development/state.md#speed).

## What it promises

- **What is outside of a body stays outside**, at any speed and with any number of small steps.
- **Nothing passes through anything**, once `tawami_each_other` is on: no cloth through itself or another one, no rope through a rope, and no solid through any of them.
- **The same bits** on x86_64, aarch64 and Windows, and with any number of threads.
- **Rest is exact, and motion has a stated mistake.** What has settled is where statics says it should be, and `tawami_unrest` says whether it has. `tawami_rest` goes the last part of the way at once, also for what lies on something or on itself, and says how much force is left where it doesn't get there. For what moves,
  `tawami_steps_wanted` says how many small steps a mistake of 1 % takes, and more are always allowed.
- **Real numbers.** A fabric has a mass, a stretch, a shear and a bending in SI units, each with a source, and no knobs from 0 to 1.

## Who does what

| Work | Project |
|---|---|
| Rigid things | [impetus](https://github.com/MacCracken/impetus) |
| What flows: water, mud | [pravash](https://github.com/MacCracken/pravash) |
| How stiff and how strong a material is | [dravya](https://github.com/MacCracken/dravya) |
| **What stays in one piece and gives way, and grains** | **tawami** |
| Shapes, and what they look like | [katachi](https://github.com/MacCracken/katachi), [hada](https://github.com/MacCracken/hada) |

## Two bundles

A game takes `dist/tawami.cyr`. A model takes `dist/tawami-model.cyr`, which has all of that, `tawami_rest`, the way into a katachi model and back, and dravya's numbers for solids. The first needs no other library. The second needs hisab and katachi in
front of it, whatever a program calls of it, and dravya for its numbers.

## Documents

- [Guides](docs/guides/getting-started.md), and [all calls](docs/reference.md) on one page
- [Plan](docs/development/plan.md): scope, design and measurements
- [Roadmap](docs/development/roadmap.md): the phases up to 1.0.0
- [Decisions](docs/adr/README.md) and [notes](docs/architecture/README.md)
- [Audit](docs/audit/2026-12-31-audit.md): what can come from a stranger, and what stays

## Build

```sh
cyrius deps
cyrius build programs/smoke.cyr build/tawami-smoke
cyrius test
bash scripts/gates.sh       # everything CI runs, on three targets
```

## License

GPL-3.0-only, see [LICENSE](LICENSE). The numbers of the fabrics are from a paper under CC BY 4.0, named [above](#fabrics) and in `src/fabric.cyr`.
