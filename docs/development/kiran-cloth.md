# Request to kiran: cloth

What kiran needs so that a level can have cloth. All code is here and was tried against kiran 2.0.1, but for what says *not tried*. The maintainer has decided on the names and on what it does (2026-12-31, [ADR 0042](../adr/0042-a-world-for-each-cloth.md)).

## 1. Files and bundles

From [`engine/src/`](../../engine/src/) and [`engine/kiran/`](../../engine/kiran/), in the style of kiran's own sources:

| Bundle | Files | Behind |
|---|---|---|
| `kiran-cloth` | `cloth.cyr`, `cloth_scene.cyr` | the core, `tawami.cyr` |
| `kiran-cloth-bodies` | `cloth_bodies.cyr` | that, `kiran-physics-3d.cyr` |
| `kiran-cloth-wind` | `cloth_wind.cyr` | `kiran-cloth.cyr`, `pavan.cyr` |
| `kiran-cloth-looks` | `cloth_looks.cyr` | `kiran-cloth.cyr`, `kiran-models.cyr` |
| `kiran-cloth-figures` | `cloth_figures.cyr` | `kiran-cloth.cyr`, `ayatsuri.cyr` of 0.9.0, `kiran-movement.cyr` |
| `kiran-cloth-audio` | `cloth_sounds.cyr` | `kiran-cloth.cyr`, `kiran-audio.cyr`, `garjan.cyr` |

The dependency is tawami 0.7.0, `dist/tawami.cyr`, with cyrius 6.7.24. The suites are in [`engine/tests/`](../../engine/tests/): `flag`, `scenes`, `looks`, `worn` and `sounds`.

## 2. Two words for levels

[`words.patch`](../../engine/kiran/words.patch) adds `cloth` and `rope` to `src/words.cyr`: `KIRAN_SCENE_CLOTH = 29`, `KIRAN_SCENE_ROPE = 30`, with their keys and lists. `bash engine/levels.sh` puts it into a copy of 2.0.1 and loads, moves, saves and loads a level again.

```toml
cloth = { size = [1.5, 1], of = "light polyester", hold = "left" }      # also mesh, itself, worn, volume, max_distance
rope = { length = 4, to = "Other pole" }                                # also thick, mass
```

A cloth has at most 40,000 meshes (`KIRAN_CLOTH_MOST`), as a level may say anything.

`kiran_cloths_start` should then call `_kiran_cloths_in_levels(w, err)?` of `cloth_scene.cyr` at its end. With `worn = true` a cloth belongs to the figure that its entity hangs on.

## 3. Places for others

Each is a small change to what is there. Without them it works as it does now, by a detour.

1. **Somebody else draws in a frame.** A game has to call `kiran_cloths_draw` between `kiran_stage_begin` and `renderer_end`. With a list of functions in `KiranStage`, as `kiran_physics_along` has one for steps, `kiran_stage_draw` would show cloth by itself: `kiran_stage_along(w, draw, err)`, each `fn(world, r: dyn KiranRenderer, err)`, called in `kiran_stage_begin` behind `_kiran_stage_models`. *Not tried*: a call through an address with a `dyn` in it.
2. **One more who makes sounds**: `_KIRAN_MAKES_CLOTH = 4` and `_KIRAN_MAKERS = 5` in `src/mix.cyr`, and `_KIRAN_VOICE_CLOTH = 7`. Now `cloth_sounds.cyr` takes the place of the weather and lets that go first.
3. **Who plays a voice**: `a.play` is one function for all sounds that are made. `cloth_sounds.cyr` puts itself in front of it, and keeps the other one in a global. A `play` for each maker would do without.

## 4. Later

- **Wind from a climate**: `all.air = &_kiran_weather_carries;`, where `all` is the `KiranCloths`, does for cloth what `kiran_wings_by_weather` does for wings. It has the same arguments. *Not tried.*
- **Hair on the screen**: soorat draws it since 2.3.0 (`SrHairPipeline`), from the rows that `tawami_hair_drawn` writes. It needs a place in `src/card.cyr`, in the pass of the models and in that of the shadows. *Not tried*, and there is no component for hair yet.
- **A lamp on a rope**: a rope doesn't pull at bodies. That is work for tawami.

## 5. What was found on the way

- impetus 2.1.1 lets a crate that was nudged rock for ever. Filed there as `2026-12-31-a-crate-that-was-nudged-rocks-for-ever.md`. `cloth_bodies.cyr` leaves alone what stands firmly, which hides most of it.
- A model stands where its `KiranTransform` is, and a body where its `KiranBodyPlace` is. Cloth on a crate shows that: the crate is 3 mm lower in impetus than where it was put. "One place for a body" on kiran's roadmap would end it.
