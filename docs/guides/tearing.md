# What tears and breaks

Cloth parts along its threads when it is pulled too hard, and [solids](#solids-that-break) between their cubes. The [canvas](../examples/canvas.cyr) and the [cheese](../examples/cheese.cyr) are whole programs.

## Cloth

```cyrius
var cloth = tawami_cloth(&w, &corner, &side, &down, 20, 20, &canvas);
var strength: TawamiStrength;
strength.along = 20000.0;                                # N/m: how hard a strip is pulled when it breaks
strength.across = 20000.0;
strength.longer_along = 0.15;                            # how much longer it is then: 15 %
strength.longer_across = 0.15;
strength.tear_along = 30.0;                              # N: the trouser test
strength.tear_across = 30.0;
tawami_tears(&w, cloth, &strength);
```

`along` is for the threads that run along `side`, `across` for those along `down`. From then on everything goes by itself.

### Drawing it

A cloth that has torn has more points than before. They come after all others in the world. Which ones belong to a mesh is what `tawami_mesh` says, for a whole cloth as well:

```cyrius
tawami_frame(&w);
if (tawami_torn(&w, cloth) != before) {                  # it has torn on: new triangles
    before = tawami_torn(&w, cloth);
    for (var j = 0; j < 20; j = j + 1) {
        for (var i = 0; i < 20; i = i + 1) {
            var ids: i64[4];
            tawami_mesh(&w, cloth, i, j, &ids);          # (i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)
            ...
        }
    }
}
```

A place in a texture goes by i and j, so it stays where it was on both sides of a tear.

### With scissors

`tawami_cut(&w, cloth, i, j, 0)` cuts at the place (i, j) of the grid along `side`, and with 1 in place of 0 along `down`. It cuts half a mesh to either side, so for a slit cut one place after the other. From an edge inward it opens at once, and in the middle of a cloth a single cut is a slit of two meshes. That is where tears begin: the canvas of the example carries 800 kg when it is whole, and 90 with a cut of 4 cm.

### The numbers

They are what data sheets of fabrics say.

- **The strength of a strip** (ISO 13934-1) is given in newtons for a strip of 5 cm. Twenty times that is what goes in here. Light cottons have some 400 N, canvas and jeans 1,000 and more.
- **The elongation at the greatest force** is from the same test, in per cent: 0.15 for 15 %. From half of it on the threads become stiff, as real ones do when they are pulled straight.
- **The tear force** is that of the trouser test (ISO 13937-2), in newtons. A thin cotton has some 5 to 15 N, canvas 30 to 100. Another test, with a pendulum (Elmendorf, ISO 13937-1), gives numbers of the same size.

These are rough ranges, to begin with, and no measured values: take your own from a data sheet. The nine fabrics of `tawami_fabric` have none, as their paper doesn't.

A tear goes straight on, unless the threads ahead take more than four times as much as those beside it. Then it turns.

### How many small steps

A tear pulls with tens of newtons at points that weigh milligrams. Ask `tawami_steps_wanted(&w, 0.05)` while something pulls. It says hundreds for a light cloth with fine meshes. With fewer it still tears where it should and holds together where it should, but the cloth gets visibly longer around the end of a tear, and the force is off by a tenth or two. Large meshes help most: twice as large ones want a third of the small steps.

### What it doesn't do

- **Sheets** (`tawami_sheet`) don't tear yet, so neither paper nor tin does.
- **A point that is held never parts.** The threads beside it do, so what hangs from a nail tears off next to it.
- **It leaves no loose threads.** The edges are smooth.
- **It goes on by one mesh in a small step at most.** With meshes of 2 cm and 20 small steps that is 24 m/s.
- It costs 0.4 ms more in a frame for each thousand points.

## Solids that break

```cyrius
var solid = tawami_solid(&w, &shape, 0.01, &cheese);
tawami_solid_tears(&w, solid, &shape, 40000.0, 15.0);    # right after it, with the same shape
tawami_each_other(&w, 0.4);                              # so that the pieces touch each other
```

- **The first number is the strength**, in Pa: how hard the stuff is pulled where it breaks, by how wide it is at that moment. Tables, and dravya's `ultimate_tensile_strength`, go by how wide it was at first. For stuff that stretches a lot, multiply that by how many times as long it is when it breaks.
- **The second is what tearing takes**, in joules for a square metre of tear. For rubber laboratories call it tear energy, for brittle stuff fracture energy or G.
- **It has to come right after `tawami_solid`**, before anything else is added to the world, with the shape that the solid was made from. The solid gets a new surface by it, cut along its cubes.

Both numbers matter. A flaw a few cubes long is enough for the second to decide: the slab of cheese in the example carries 5 kg when it is whole, 1.5 with a cut of 1 cm, and 0.7 with one of 3 cm.

Some rough numbers to begin with. They aren't measured values: look yours up.

| | young, Pa | strength, Pa | tearing, J/m² |
|---|---|---|---|
| jelly | 10,000 to 50,000 | 5,000 to 20,000 | 1 to 10 |
| soft cheese | 100,000 to 300,000 | 20,000 to 60,000 | 5 to 20 |
| rubber | 1 to 5 million | 5 to 25 million | 1,000 to 20,000 |

### Drawing a solid that can break

Its shape no longer says what there is to see. These do:

```cyrius
var corners = tawami_rind_corners(&w, solid);            # how many
var triangles = tawami_rind_triangles(&w, solid);
tawami_rind_places(&w, solid, &places);                  # each frame: 3 f64s for each corner
if (tawami_solid_torn(&w, solid) != before) {            # only then there are new ones
    tawami_rind_homes(&w, solid, &homes);                # where each corner was in the shape
    tawami_rind_faces(&w, solid, &faces);                # 4 words each: three corners, and which triangle of the shape
}
```

The surface is closed, but for gaps too small to see where a shape only just touches a cube. Corners keep their numbers, and new ones come at the end. The fourth word of a face says of which triangle of the shape it is a piece, or -1 for what was within: give that another material. For a place in a texture use the homes, inside as well as outside.

With the second bundle, `tawami_rind_to_katachi(&w, solid, &m, "loaf", crust, crumb, 0.1)` makes a part of a model from all that, with one material for the outside and one for what was within.

### With a blade

```cyrius
tawami_solid_cut(&w, solid, &blade);                     # a triangle: 3 places of 3 f64s, where they are in the shape
```

Two cubes part when the blade goes between their middles. So a slanting cut has steps, and one that ends inside leaves a slit, from which the solid may go on tearing. A blade with four corners is two triangles.

### How it looks and what it costs

- **Pieces are made of cubes**, with flat sides and right angles inside. Smaller cubes look better and cost more: half the size is eight times as many.
- **What bends needs two cubes across it**, or it tears too late. A strip one cube thick needs 1.4 times the pull in the trouser test.
- **Take 40 small steps or more**: with fewer it is too soft, and tears late ([how many](soft-solids.md#how-many-small-steps)).
- **125 cubes that break into pieces take some 60 ms for a frame** while the pieces lie on each other, and more threads hardly help. With 1,000 cubes in hundreds of pieces it is seconds. So let large things break into few pieces: with large cubes, or stuff that takes much energy to tear.
- **A solid that could tear costs 1.5 times as much** as one that can't.
- **Without `tawami_each_other` pieces go through each other.** They still touch bodies.
- `tawami_solid_surface` and `tawami_into_katachi` still say where the corners of the shape are. That is no surface any more once it has torn.
