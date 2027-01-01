# Sheets

Metal, paper and plastic: what springs back while it is bent a little, and stays bent when it was too much. A [whole program](../examples/spring-back.cyr) bends four metals and prints what stays.

```cyrius
var s: TawamiSheet;
s.density = 8910.0;                                      # kg/m³: soft copper
s.young = 117000000000.0;                                # Pa
s.poisson = 0.346;
s.thick = 0.0002;                                        # m
s.yields = 69000000.0;                                   # Pa: from here on it stays longer
s.harden = 0.0;                                          # how stiff it still is then, as a part of `young`
var sheet = tawami_sheet(&w, &corner, &side, &down, 30, 20, &s);
```

`tawami_sheet` takes the same as `tawami_cloth`, and what it makes is a cloth in every other way: it touches bodies, itself and others, sleeps, feels the wind, and becomes a part of a model by `tawami_to_katachi`. It keeps half of its thickness away from what it touches; `tawami_thick` changes that.

[dravya](https://github.com/MacCracken/dravya) has the numbers of nine metals and plastics, each with its source. In the second bundle, which needs [hisab and katachi](a-cloth-in-a-model.md#what-the-project-needs) as well:

```cyrius
var metal: DravyaMaterial;
dravya_material_copper(&metal);
var bad = tawami_sheet_from_dravya(&s, &metal, 0.0002);
```

What is brittle, like glass, or breaks before it flows, like rubber, always springs back. Nothing breaks yet.

## Moving it

**Lead it, and don't jerk it.** `tawami_lead(&w, point, x, y, z)` holds a point and takes it there evenly within the next frame. `tawami_move` puts it there at once, and a sheet stays bent by that alone ([note 019](../architecture/019-too-much-is-a-force.md)). Begin and end slowly:

```cyrius
for (var i = 1; i <= 60; i = i + 1) {
    var z: f64 = f64_from(i) / 60.0;
    z = z * z * (3.0 - 2.0 * z);
    tawami_lead(&w, corner_point, 0.3 * z, 0.0, 0.0);
    tawami_frame(&w);
}
tawami_let_go(&w, corner_point);
```

The same goes for letting go. What is bent far and let go at once swings back so hard that it bends itself the other way a little, as it does in your hand.

## How many small steps

Metal is stiff for its weight. Ask `tawami_steps_wanted(&w, 0.01)`, and set them with `tawami_rate`. The number goes with the thickness over the square of a mesh's side: a strip of steel 5 mm thick wants 200 in a frame with links of 10 cm, and 800 with links of 5. So take the largest meshes that still show the form. With too few it bends in the wrong places. Foil and paper are easy.

A sheet of 32 × 32 points takes 14 ms for a frame of 20 small steps with one thread, and 2.3 ms with eight.

## What is right, and what isn't

- What stays of a bend, along either thread, for any way of bending to and fro: as a section of fibres has it that are elastic up to a limit. A strip of steel springs back as the formula says within half a per cent.
- What stays of a pull: by the rule of von Mises, and the volume stays the same.
- **It is never drawn out by more than a half**, nor pressed to less than two thirds. After that it is springy. Real metal has torn by then.
- **Bending and pull don't know of each other.** Tight and bent at once, it yields too late.
- **A wide sheet is stiffer than a strip**, by 1/(1 - poisson²), as it can't become narrower. Here every thread is a strip. For a wide one take `young` that much larger, and `yields` by 2/√3.
- Against pure twist it is too stiff, by 1 + poisson.
- `tawami_rest` takes a sheet as it is bent by then, and finds its exact rest. It bends nothing for good.
- A rope doesn't stay bent. For a flat wire take a sheet of one mesh across.
