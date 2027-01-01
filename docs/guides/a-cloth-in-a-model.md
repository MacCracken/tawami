# A cloth in a model

A cloth falls, comes to rest, and becomes a part of a [katachi](https://github.com/MacCracken/katachi) model. The whole program is [docs/examples/model.cyr](../examples/model.cyr); [docs/examples/stool.cyr](../examples/stool.cyr) does the same with a stool that has legs.

```cyrius
tawami_thick(&w, cloth, 13 * 13, 0.0005);                            # half its thickness, in metres
tawami_settle(&w, 2.0);
var left: f64 = tawami_rest(&w);                                     # newtons: what nothing holds
var cotton = katachi_material(&m, "cotton", 0xB03A2E, 0.0, 0.9);
tawami_to_katachi(&w, cloth, &m, "cloth", cotton, 0.1, 0.001);       # a texture 10 cm wide; a millimetre thick
```

## What the project needs

`dist/tawami-model.cyr` in place of `dist/tawami.cyr`, and in `cyrius.cyml` hisab 3.6.2 and katachi 0.9.0 as well, in front of tawami. A program that never calls `tawami_to_katachi` can leave those two out; the compiler then
warns of katachi's functions, which it doesn't need.

A cloth in folds should not go through itself: `tawami_each_other(&w, 0.4)` before it falls sees to that, and lets it rub with 0.4.

## Its exact place

Small steps bring a cloth nearly to rest. `tawami_rest` moves it the last fraction of a millimetre, to where nothing pulls any more, and returns the largest force that is left on a point. Below 1e-8 N it has arrived.

- **It takes time**: half a second for 13 × 13 points on a table, some seconds for 21 × 21, and a minute for 45 × 45 with eight threads (`tawami_threads`).
- **It doesn't always arrive.** Then more is left, and the cloth is where it was, or nearer. Let it settle for another second or two and call it again. For a picture it makes no difference: what is missing is a few hundredths of a millimetre.
- **A cloth that is still falling or sliding** has no such place. Look at `tawami_unrest` first: below a few hundredths of a newton it lies.

## How thick

- **As thick as the fabric is.** Give `tawami_thick` half of it and `tawami_to_katachi` all of it. The cloth then lies on things exactly, and is nowhere in them.
- **0.0 makes a single layer**: half as many triangles, and enough from a few metres away. Its material becomes two-sided. Give `tawami_thick` half a millimetre all the same: a cloth in the same plane as the table flickers.
- **Folded flat** the two inner layers lie on each other, and katachi's check finds nothing wrong. Only where cloth is crumpled to a point can they cross, over less than its thickness. A cloth that may go through itself does so in the model too: give it `tawami_each_other`.
- **Too thick for its folds** is an error, `TAWAMI_ERR_FOLD`, and the model isn't written. A fabric doesn't come near it: the cloth on the stool, with meshes of 2 cm, can be made 3 cm thick, and 5 cm is too much.

## The texture

u runs along the cloth's `side` and v along its `down`. The size says how many metres of cloth one width of the texture covers: 0.1 for a weave that was photographed at 10 cm. It repeats.

For one picture on the whole cloth, call `katachi_uv_fit(&m, part, 0.0, 0.0, 1.0, 1.0)` afterwards.

The front is the side from which `side` goes to the right and `down` goes down. A cloth on a table with `side` along +x and `down` along +z has it above. From behind, a print is mirrored.

## When it goes wrong

No call needs checking on its own. If there is no part, the model has an error, `katachi_save` writes nothing, and `tawami_error_text(tawami_error(&w))` says why. The model has the same words: `katachi_error_about(&m)`. What is wrong with the model itself, such as a material that isn't there, only `katachi_error_text` says.
