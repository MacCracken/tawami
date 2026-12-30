# Sand and snow

Sand, gravel, grain, coffee: thousands of small balls that fall, pile up, slide and come to rest. The [heaps](../examples/sand.cyr), the [hammock](../examples/hammock.cyr) and the [pail](../examples/pail.cyr) are whole programs.

```cyrius
var s: TawamiSand;
s.radius = 0.002;                                        # m: grains of 4 mm
s.uneven = 0.1;                                          # some up to a tenth larger or smaller
s.density = 2650.0;                                      # kg/m³, of the stone, not of the heap
s.slope = 0.65;                                          # how steep a heap of it stands: the tangent, 33 degrees
s.sticks = 0.0;                                          # Pa: how hard one has to pull until it parts. Dry: not at all
var kind = tawami_sand(&w, &s);

var id = tawami_grain(&w, kind, x, y, z);                # a grain, at rest
tawami_push(&w, id, 0.0, -0.5, 0.0);                     # and thrown
```

A grain is a point like any other: `tawami_where` says where it is, `tawami_move`, `tawami_hold` and `tawami_push` work on it, and it touches every body. `tawami_grain_radius` says how large it is, for whoever draws it. Grains can't be taken away, but one that is needed somewhere else can be moved there.

## How steep

`slope` is what you see when you pour it. It isn't how the grains rub: these don't turn, so they need less of that than real ones, and the library works it out.

| | Degrees | `slope` |
|---|---|---|
| flax seed, small and smooth | 21 to 25 | 0.38 to 0.47 |
| dry sand | 33 to 35 | 0.65 to 0.7 |
| chalk, in lumps with edges | 45 | 1.0 |

At least 0.22, which is what a heap has that doesn't rub at all, and at most 1.6. The slope of a poured heap is within some 5 % of this. Small heaps of a few hundred grains are flatter by up to a tenth, and those with grains of several centimetres as well. These angles are those of [handbooks](../sources.md), which differ by some degrees with the shape of the grains and how it was measured. For yours, pour a cup of it and measure.

Give the floor some rubbing, 0.5 or more, or the heap spreads on it.

## Wet sand, and snow

`sticks` is a strength, as for [solids that break](tearing.md#solids-that-break). Grains that have touched hold on to each other until one pulls harder than that, and hold again wherever they touch next.

| | `density` | `slope` | `sticks` |
|---|---|---|---|
| dry sand | 2650 | 0.67 | 0 |
| wet sand | 2650 | 0.67 | some 600 for grains of 1 mm |
| snow, loose when it falls, and packs when it is pressed | 900 | 0.7 | 500 to 3,000 |

- A wall of wet sand stands up to about `sticks` / 3,000 metres: 20 cm with 600 Pa. That is for real sand, and so it is here. Take more for a higher castle.
- The number for wet sand comes from the force that water between two grains of a millimetre holds at most, 4e-4 N ([sources](../sources.md)). Finer sand is stronger, in proportion. Snow is anything from next to nothing to a hundred times as strong, by its age. What is in the table looks right.
- **Ask for the small steps**: `tawami_steps_wanted(&w, 1.0)`. The stronger and the finer, the more: 1,000 Pa takes 20 for grains of 8 mm, and 90 for 2 mm. With fewer it is weaker than you said.
- Snow falls as single grains from a little above, and gently. What is made as a full block isn't loose.
- A pail, a mould or a snowball: let the grains fall into a world with walls, and copy them from there into the other one, as the [pail](../examples/pail.cyr) does.

## How large, how many

Grains of 2 to 5 mm look like coarse sand from two metres away. Real sand has a tenth of that, and a thousand times as many grains.

- A frame of 20 small steps takes some microseconds for each grain, and less with several threads ([speed](../development/state.md#speed)). A few thousand are fine for a game, ten thousand with several threads.
- **Let it sleep.** After `tawami_sleep(&w, 0.001)` a heap at rest costs next to nothing. A grain that falls on it wakes all that touch each other, a second later they sleep again.
- What costs most is much sand that falls at once.

## How many small steps

20 in a frame, as usual, are right for grains of 2 mm and more. Finer grains want more: a tenth of the size, three times as many. With too few a deep bed gets a little too dense, from below, when something falls onto it. `tawami_rate(&w, 60, 10)` does for a flat heap of coarse grains.

Leave `uneven` at 0.1 or so. Grains of one size lie down in rows, like cannonballs.

## On cloth, on jelly, in a bag

```cyrius
tawami_each_other(&w, 0.5);                              # everything touches everything, and rubs that much
```

Then cloth, ropes and solids carry grains and are pushed by them. Nothing gets through, at any speed.

- **Ask for the small steps**: `tawami_steps_wanted(&w, 0.1)` while the sand lies there, and set them with `tawami_rate`. Sand weighs many times what the cloth does under it, and with too few small steps the cloth trembles, or throws it out ([note 024](../architecture/024-what-carries-much-wants-small-steps.md)). 40 to 60 are usual.
- **Take wide meshes.** A cloth with meshes of 2 cm carries the same sand with half of the small steps that one of 1 cm takes, and looks the same under it.
- Hold a cloth by a side or a rim, and not by one point: a corner of 0.01 g would have to carry everything.
- Some drag, `tawami_drag(&w, 1.0)`, calms it, and `tawami_sleep` ends it.

## What it doesn't do

- Single grains don't roll. One on a slope stays where a marble would run off.
- Grains don't stick to bodies, cloth or solids, and wet ones never dry.
- `tawami_rest` leaves grains where they are. `tawami_settle` brings them to rest. In a cloth it takes its time: some eight seconds until its threads have learned what they carry.
