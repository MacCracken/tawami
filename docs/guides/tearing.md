# Cloth that tears

A cloth that is pulled too hard parts along its threads. The [canvas](../examples/canvas.cyr) is a whole program.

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

## Drawing it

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

## With scissors

`tawami_cut(&w, cloth, i, j, 0)` cuts at the place (i, j) of the grid along `side`, and with 1 in place of 0 along `down`. It cuts half a mesh to either side, so for a slit cut one place after the other. From an edge inward it opens at once, and in the middle of a cloth a single cut is a slit of two meshes. That is where tears begin: the canvas of the example carries 800 kg when it is whole, and 90 with a cut of 4 cm.

## The numbers

They are what data sheets of fabrics say.

- **The strength of a strip** (ISO 13934-1) is given in newtons for a strip of 5 cm. Twenty times that is what goes in here. Light cottons have some 400 N, canvas and jeans 1,000 and more.
- **The elongation at the greatest force** is from the same test, in per cent: 0.15 for 15 %. From half of it on the threads become stiff, as real ones do when they are pulled straight.
- **The tear force** is that of the trouser test (ISO 13937-2), in newtons. A thin cotton has some 5 to 15 N, canvas 30 to 100. Another test, with a pendulum (Elmendorf, ISO 13937-1), gives numbers of the same size.

These are rough ranges, to begin with, and no measured values: take your own from a data sheet. The nine fabrics of `tawami_fabric` have none, as their paper doesn't.

A tear goes straight on, unless the threads ahead take more than four times as much as those beside it. Then it turns.

## How many small steps

A tear pulls with tens of newtons at points that weigh milligrams. Ask `tawami_steps_wanted(&w, 0.05)` while something pulls. It says hundreds for a light cloth with fine meshes. With fewer it still tears where it should and holds together where it should, but the cloth gets visibly longer around the end of a tear, and the force is off by a tenth or two. Large meshes help most: twice as large ones want a third of the small steps.

## What it doesn't do

- **Sheets** (`tawami_sheet`) don't tear yet, so neither paper nor tin does.
- **A point that is held never parts.** The threads beside it do, so what hangs from a nail tears off next to it.
- **It leaves no loose threads.** The edges are smooth.
- **It goes on by one mesh in a small step at most.** With meshes of 2 cm and 20 small steps that is 24 m/s.
- It costs 0.4 ms more in a frame for each thousand points.
