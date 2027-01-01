# Soft solids

Jelly, foam and rubber in any closed shape. The [cord](../examples/rubber.cyr), the [ball in a vice](../examples/vice.cyr) and the [lumps of clay](../examples/clay.cyr) are whole programs.

## A solid in a game

```cyrius
var stuff: TawamiStuff;                                  # like jelly
stuff.density = 1000.0;                                  # kg/m³
stuff.young = 50000.0;                                   # Pa: how stiff
stuff.poisson = 0.45;                                    # 0 for cork, 0.4997 for rubber
var shape: TawamiShape;                                  # its surface, closed: corners and triangles
shape.places = &places;                                  # 3 f64s for each corner, in metres
shape.corners = 8;
shape.faces = &faces;                                    # 3 numbers of corners, counter-clockwise from outside
shape.triangles = 12;
var solid = tawami_solid(&w, &shape, 0.025, &stuff);     # filled with cubes of 2.5 cm
tawami_solid_put(&w, solid, &at, &side, &up);            # where it begins, and how it is turned
```

Then, for each picture:

```cyrius
tawami_frame(&w);
tawami_solid_surface(&w, solid, &places);                # where the corners are now: draw them with the same triangles
```

`tawami_solid` returns the number of its first point, and has `tawami_solid_points` of them. They are points like any others: `tawami_hold` holds one, a spring can pull at it, `tawami_push` gives it a speed. A solid needs no rope or cloth beside it, and goes with either.

Go through them from the first one on, and take `tawami_solid_points` of them. Behind them there may be more, for the corners of its surface that ride between them. Those can be looked at (`tawami_where`), but holding, moving or pushing one is an error.

## What it touches

- **Bodies**, from the beginning: `tawami_floor`, `tawami_ball` and the others. Nothing has to be switched on.
- **Cloths, ropes, other solids, and itself**, once `tawami_each_other(&w, rub)` is called. As with cloth, they must not be in each other to begin with.
- `tawami_solid_thick(&w, solid, far)` keeps it that far away from bodies, and from other things by what both of them keep. Without it things stay a tenth of a millimetre apart.
- `tawami_pressure` says how hard all of it presses on a body.

```cyrius
var ground = tawami_floor(&w, &place, &up, 0.5);         # rubs with half of what presses
var one = tawami_solid(&w, &shape, 0.025, &stuff);
var two = tawami_solid(&w, &shape, 0.025, &stuff);
tawami_solid_put(&w, two, &above, &side, &up);
tawami_each_other(&w, 0.5);
tawami_sleep(&w, 0.001);                                 # what has come to rest costs nothing
```

What touches is the shape's surface, cut so finely that no side is longer than one and a half cubes ([ADR 0030](../adr/0030-a-solid-touches-with-its-surface.md)).

- **How exact the pressure is spread** depends on the cubes under it. Where a ball is pressed flat, and that is three cubes wide from its middle to its rim, the force is within 2 % of Hertz's formula. With two it is 4 %, and with one 19 %. How much something presses in all is right for any number of cubes.
- **Take no finer surface than you need.** One with sides about as long as the cubes is right. Each side and face is looked at when something is near, and that is most of what contact costs.
- **What two hard blows leave of a spin** is a tenth to a quarter too little.
- **Wind blows past it.** Only cloth and rope feel the air.

## What keeps a dent

Clay, wax, dough and soft metal stay deformed when it was too much for them:

```cyrius
var lump = tawami_solid(&w, &shape, 0.02, &stuff);
tawami_solid_yields(&w, lump, 20000.0, 0.0);             # from 20 kPa on, and then with no more
...
var much: f64 = tawami_solid_flowed(&w, lump);           # 0.1: as if it had been pulled a tenth longer, once
```

- **The first number is the yield strength**, in Pa: at which pull or pressure the stuff begins to flow. A material of dravya has it as `yield_strength`. The smaller it is beside `young`, the less springs back.
- **The second is how stiff it still is while it flows**, as a part of `young`, from 0 to below 1. Take 0 for clay, and a few hundredths for most metals.
- **It can be asked for at any time**, also with other numbers later: wax that gets warm. With a strength that nothing reaches, such as 1e12, the solid is springy again, in the form that it has by then.
- **Yielding goes by shape, not by volume** (the rule of von Mises). What is pressed from all sides keeps nothing of it.
- **Weights and blows leave the dent they should**, and what springs back is right as well. A pressed block is within 0.04 % of its formula. A bar that is bent keeps what it should within 1 % with four cubes across. With two it is 1 % too little when it was bent far, and 15 % when it was bent just beyond the limit.
- **A cube is never drawn out to more than some 1.8 times its length, nor pressed to less than half.** After that it is springy. So a lump doesn't become a cake.
- **Take enough small steps** ([below](#how-many-small-steps)): with too few it flows too much.
- **It takes some two and a half times as long** as jelly.

The surface goes along with the cubes, so a dent has to be some cubes wide to show. A finger's print in a lump of ten centimetres wants cubes of half a centimetre, and that is 8,000 of them.

## What breaks

`tawami_solid_tears` lets a solid break, by its strength and by what tearing takes ([guide](tearing.md#solids-that-break)).

## How large the cubes should be

- **Two across the thinnest part** are enough for 1 to 2 %, as long as its sides go along the cubes. One is enough for a wobble that only has to look right, but not for a band that is stretched by more than a fifth between two hooks: that would twist by itself.
- **Lay it straight, then turn it.** The cubes lie along x, y and z of the shape. A bar that lies askew in them is up to 44 % off with two cubes across ([ADR 0028](../adr/0028-cubes-not-tetrahedra.md)). So make the shape with its long sides along the axes, and turn the solid with `tawami_solid_put`.
- **The surface bends only where it has corners.** A long side with corners at its ends stays flat while the solid bends. Give it a ring of corners for each cube or so.
- **1,000 cubes take 2.7 ms a frame** with one thread and 20 small steps, and 0.7 ms with eight. 64 cubes take 0.2 ms. What it costs when they touch is [below](#what-contact-costs).

## What contact costs

A frame of 20 small steps, in ms, on a quiet Ryzen 7 5800H:

| | 1 thread | 8 |
|---|---|---|
| a block of 1,000 cubes, in the air | 2.7 | 0.7 |
| the same, on a floor | 3.1 | 0.9 |
| a ball of 300 cubes on a floor | 2.9 | |
| two such balls, one falling over the other | 16 | 4.2 |
| a cloth of 16 × 16 points over such a ball | 10 | |

A box is the cheapest thing to touch, as the corners of its surface are points of its lattice. What isn't a box takes more, and most of that is the search for what is near what, as soon as `tawami_each_other` is on. So give a round thing no more corners than you need, and let what lies still sleep.

## How many small steps

`tawami_steps_wanted(&w, 0.01)` says how many a mistake of 1 % takes, in how fast it swings. For blocks of four cubes along each side:

| | 1 cm: 1 % | 10 % | 3 cm: 1 % | 10 % |
|---|---|---|---|---|
| soft jelly, 10 kPa | 38 | 12 | 13 | 4 |
| jelly, 50 kPa | 85 | 27 | 29 | 9 |
| rubber, 4.45 MPa | 765 | 242 | 255 | 81 |
| steel, 200 GPa | more than 10,000 | the same | the same | 6,368 |

With fewer it is softer than it should be, and never flies apart by that ([note 017](../architecture/017-few-steps-make-a-solid-soft.md)). So for a game take 20 and what looks right. What rests has no such mistake, whatever the number.

Steel is better left to [impetus](https://github.com/MacCracken/impetus), which moves what is rigid.

## At rest, for a model

```cyrius
tawami_rate(&w, 60, 200);
tawami_settle(&w, 10.0);                                 # seconds: the cubes learn what they have to carry
var left: f64 = tawami_unrest(&w);                       # newtons that nothing holds
```

`tawami_rest` is for cloth and rope. It leaves solids where they are, so settle them before. A cloth that lies on a solid comes to rest on it.

While it settles, a solid that carries a lot needs enough small steps for what it has learned, or it flies apart. `tawami_steps_wanted` counts that in, but knows it only once it has settled a little. Begin with 100 for soft stuff and 200 for rubber, and ask then.

## From katachi, and back

With the second bundle a part of a [katachi](https://github.com/MacCracken/katachi) model becomes a solid, and takes the form that the solid has in the end:

```cyrius
var solid = tawami_from_katachi(&w, &m, part, 0.01, &stuff);
tawami_settle(&w, 10.0);
tawami_into_katachi(&w, solid, &m, part);
```

## Numbers of real materials

[dravya](https://github.com/MacCracken/dravya) has them, each with its source:

```cyrius
var material: DravyaMaterial;
dravya_material_rubber(&material);                       # vulcanized: 4.45 MPa, 0.4997, 1091 kg/m³
tawami_from_dravya(&stuff, &material);                   # TAWAMI_ERR_NONE, or what is wrong with it
```

A program that calls this takes the second bundle, with [hisab and katachi](a-cloth-in-a-model.md#what-the-project-needs), and lists dravya:

```toml
[deps.dravya]
git = "https://github.com/MacCracken/dravya.git"
tag = "2.2.1"
modules = ["dist/dravya.cyr"]
```

What no table has can be measured: hang a weight on a strip and see how much longer it gets. Young's modulus is the weight in newtons over the strip's section in square metres, over the part by which it became longer. For most soft stuff with water in it Poisson's ratio is near 0.5; for foam it is between 0 and 0.3. The numbers for jelly here are no measured ones, but in the range of what
wobbles.

The law is the simplest one for rubber. It is good up to about one and a half times the length. Real rubber gets softer after that, and much stiffer before it breaks, and it warms up and swings less long. None of that is in here.
