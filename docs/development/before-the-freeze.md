# Before the freeze

What has to be settled before the calls are frozen with 0.9.0 ([roadmap](roadmap.md#090--freeze)). Names and shapes can change one last time then. Nothing here is decided: that is the maintainer's. Whoever uses tawami and misses something, or works around it, adds a line.

## Found by reading all 118 calls together (2026-12-31)

| What | Why it is odd | A proposal |
|---|---|---|
| `tawami_thick(w, first, count, far)`, `tawami_solid_thick` | They take **half** the thickness. `thick` in `TawamiSheet`, in `TawamiStyle`, in `tawami_fabric_thick` and in `tawami_to_katachi` is all of it. Who mixes them up has a cloth twice as thick | `tawami_away` and `tawami_solid_away`, as `away` in `tawami_hair` is the same thing |
| `tawami_pressure(w, i, out)` | It is about a body, and all others about bodies begin with `tawami_body_` | `tawami_body_pressed` |
| `tawami_wind_here` and `tawami_wind_at` | The one reads the wind at a height, the other sets it. The names don't say which | `tawami_wind_read` for the first |
| `tawami_fabric(which, f)` | What it fills comes last. In `tawami_fibre_hair(f, hairs)`, `tawami_sheet_fabric(f, s)`, `tawami_from_dravya(stuff, material)` and `tawami_sheet_from_dravya` it comes first | One order for all five: what is filled comes first |
| The same five | Two return 1 or 0, three an error code | An error code for all |
| `tawami_move`, `tawami_body_put`, `tawami_solid_put`, `tawami_hair_jump`, `tawami_jump` | Three words for "somewhere else at once", and `move` sounds as if it took time | `put` for a thing, `jump` for what takes all that hangs on it along |
| Some hundred records such as `TawamiFour` and `TawamiTile` | They are the library's own, and look as if they were for everybody | An underscore in front, as in katachi. For programs there are eleven: `TawamiWorld`, `Fabric`, `Sheet`, `Stuff`, `Shape`, `Strength`, `Air`, `Fibre`, `Style`, `Sand` and `Gives` |

## What is missing

- **A cloth or a rope that is put somewhere else**, with all that hangs on it, as `tawami_hair_jump` does for hair. Now it takes a `tawami_move` for each point. Who leads its edge there instead flings it, and that costs seconds ([ADR 0043](../adr/0043-what-is-flung-is-looked-for-by-its-way.md)).

## To be asked

- Does the freeze wait until kiran has taken the cloth ([request](kiran-cloth.md)), as katachi's waited for kiran's port? What comes up there could still change a call.
