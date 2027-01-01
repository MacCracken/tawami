# Hair, and other strands with a shape

A strand is a long thin thing that has a shape of its own: a hair with its waves, a lock, a wire, a blade of grass. It bends, twists and springs back as a beam does, and keeps its length. [A lock of hair](../examples/curl.cyr), [a head that walks](../examples/walk.cyr) and [what is drawn of one](../examples/hairs.cyr) are whole programs.

## A head of hair

```cyrius
var lock: TawamiFibre;
tawami_fibre_hair(&lock, 333.0);                         # 333 human hairs side by side, that move as one

# 300 strands of 16 links: at `places` the 17 places of the first one from its root on, then those of the second …
var hair = tawami_hair(&w, places, 300, 16, &lock, 0.001);       # and they stay a millimetre away from bodies
```

**The places are its shape at rest**, with every wave and curl. When it begins to move it hangs down from there. The first link of each strand is held, so it leaves the head as it grew. Three hundred strands stand for a hundred thousand hairs. The bodies that it lies on are simple ones: a ball for the head and capsules for the neck and the shoulders ([`tawami_ball`](getting-started.md)).

| | |
|---|---|
| `tawami_hair_point(&w, hair, strand, j)` | the number of a point, for `tawami_where` and all others that ask for one. j = 0 is the root |
| `tawami_hair_strands(&w, hair)`, `tawami_hair_links(&w, hair)` | how many strands it has, and how many links each |
| `tawami_hair_touches(&w, hair)` | lets the links touch bodies too, and not only the points: for what is thin or has edges. It takes twice the time |

### The head turns

```cyrius
tawami_hair_lead(&w, hair, &at, &turn);                  # before each frame: where it is at its end
```

`turn` is a quaternion x, y, z, w, as in glTF, and turns the head about the origin; `at` moves it from there. Both are meant from how it was made. Each strand leaves the head as it grew, and turns about itself with it. Where the skin moves as well, `tawami_hair_lead_each` takes a place and a quaternion for each root.

### The figure walks

Don't lead the hair and the head and the shoulders each by themselves, but carry the whole world with the figure, in which they stand still:

```cyrius
tawami_carry(&w, &at, &turn);                            # before each frame: where the figure is at its end
```

The head, its neck and the roots stay where they are in the world, and everything that isn't held feels how it speeds up, brakes and turns, as people do in a bus. That is exact, and goes for cloth, ropes and all else in it ([ADR 0038](../adr/0038-the-world-is-carried.md)). Give each figure a world of its own. `tawami_where` says where a point is in the world; to draw it, turn and move it as the figure. Gravity and wind are told as they are outside. What moves against the rest of the figure, such as an arm, is led within its world ([bodies that move](bodies-that-move.md)).

When the figure appears in another place, `tawami_jump` puts its world there, and nobody feels it. `tawami_hair_jump` does so for a head within its world.

## Hair among hair

The strands of a head feel each other. They push each other apart where they crowd, with the pressure that was measured in a real ponytail, so hair has its body: a ponytail hangs as wide as a real one, within a tenth with 200 strands, and hair that lies on a head or a shoulder is up to 1.3 cm thick. They slow each other down, and one shelters the next from the wind ([ADR 0039](../adr/0039-hair-among-hair-by-a-grid.md)).

```cyrius
tawami_hair_crowds(&w, hair, 1.5);                       # fuller hair than that
```

1.0 is the real one, and as it is from the start. Up to 3.0 it stands away further. With 0.0 strands don't feel each other at all. It takes a fifth to a third more time. What is finer than a cell of its grid isn't seen: 2.5 cm for 300 strands.

## The wind

`tawami_air` and `tawami_wind` blow at hair as at all else ([guide](wind.md)). A strand feels it by how broad it is, `broad` in its `TawamiFibre`: 14 mm for a lock of 333 hairs, as hair that hangs freely fills only a hundredth of its space. Alone such a lock falls with at most 1.5 m/s. In a head it feels what those before it have left of the wind. All of a strand feels the wind that blows at the height of its middle.

## What is drawn

Between the strands that move lie the many hairs that are seen. First say once how many there are, and how they look:

```cyrius
var style: TawamiStyle;
tawami_hair_plain(&style);                               # half a millimetre broad, a little gathered, no small curls
tawami_hair_sow(&w, hair, 10000, &style);
```

Then ask for them in each frame that is drawn:

```cyrius
var points = tawami_hair_drawn_points(&w, hair, 2);      # of each hair, with 2 pieces for each link: 33
var out = fl_alloc(16 * 10000 * points);                 # once
tawami_hair_drawn(&w, hair, 10000, 2, out);              # hair by hair, each from its root on
```

**For each point there are four f32s**: x, y, z, and how broad the hair is there, in metres. Draw a ribbon through them that faces the viewer. They are places in the world, as from `tawami_where`: when the world is carried, turn and move them as the figure. To draw them with the light of hair is the work of the renderer.

| `TawamiStyle` | | plain |
|---|---|---|
| `thick` | how broad a hair is at its root, in m. A real one has 0.08 mm, and one that is drawn stands for ten | 0.0005 |
| `tip` | how much of that is left at its end | 0.2 |
| `gather` | how much hairs gather into locks towards their ends. With 1.0 all end at their strand | 0.3 |
| `curl`, `pitch` | small curls: how far from the middle, and how long a turn is, in m. For what is finer than the links | 0.0, 0.02 |
| `stray` | how far a hair may be from its place at its end, in m | 0.004 |

**For a head that is far away, draw fewer**: `tawami_hair_drawn(&w, hair, 1000, 1, out)` takes the first thousand, which are spread over all of the head, and makes each as much broader as there are fewer, up to eight times. One piece for each link is enough there.

10,000 hairs take 2.2 ms with one thread and 0.45 with eight. Where neighbours fall to different sides, at a parting, a hair goes along with the nearest strand ([ADR 0040](../adr/0040-hairs-that-are-drawn.md)).

## Single strands

```cyrius
var first = tawami_strand(&w, &places, 16, &lock);       # through 17 places: the number of its first point
tawami_hold(&w, first);
tawami_hold(&w, first + 1);                              # its first link is held, as in a head
```

Its other points follow in order. `tawami_hold`, `tawami_lead`, `tawami_push` and `tawami_thick` work on them as on all others. The strands of a head are strands, too: they are asked for by the number of their root.

| | |
|---|---|
| `tawami_strand_tension(&w, first, link)` | how hard a link pulls, in newtons. The first free one carries the rest |
| `tawami_strand_side(&w, first, link, &out)` | to which side a link looks: a unit vector across it, which turns with it. For whoever draws something flat along it |
| `tawami_strand_links(&w, first)`, `tawami_strands(&w)` | how many links it has, and how many strands there are |

## How many links, how many steps

**A link should be turned by no more than some 40 degrees** against the one before it at rest. For waves with a radius of 2.6 cm, as wavy hair has, that is 1.8 cm. With twice the links the mistake is a quarter. This is what that means for a rod of 20 cm that hangs, and for how fast a strand swings:

| Links | hangs too low or too high by, at most | swings too slowly by |
|---|---|---|
| 8 | | 0.3 % |
| 10 | 0.5 mm as a hook, 3 mm when it winds | |
| 16 | | 0.07 % |
| 20 | 0.1 and 0.7 mm | |
| 32 | | 0.02 % |

**Short links want more small steps.** The stiffer a strand is against its weight, and the shorter its links, the faster it trembles. Where a small step is too long for that, it takes two shorter ones of its own in it. When these aren't enough either it is made softer, so that nothing flies apart. Then it hangs too low. `tawami_steps_wanted(&w, 0.1)` says how many small steps a frame needs so that this doesn't happen. For hair of 28 cm:

| Links | of | small steps in a frame, at least |
|---|---|---|
| 8 | 35 mm | 2 |
| 12 | 23.3 mm | 3 |
| 16 | 17.5 mm | 5 |
| 24 | 11.7 mm | 10 |
| 32 | 8.8 mm | 18 |
| 48 | 5.8 mm | 39 |

With as many as that, where a strand hangs doesn't depend on them any more, and while it is thrown about it is at most half a millimetre from where it should be. A wire that is 300 times as stiff as hair needs 17 times as many. So for a game take the longest links that the waves allow.

**Take twice as many where a spring pulls at a strand**, a ribbon or an earring. With just enough of them, one strand in 200 of this kind slowly began to tremble in our trials, and with twice as many none did. Bodies don't do that.

## What it is made of

| | mass, kg/m | bend, N·m² | twist, N·m² | stretch, N | broad, mm |
|---|---|---|---|---|---|
| one human hair | 6.5e-6 | 8e-9 | 5.3e-9 | 19.6 | 0.079 |
| a lock of 333 | 2.2e-3 | 2.7e-6 | 1.8e-6 | 6,500 | 14.4 |

That is what `tawami_fibre_hair` gives: all but how broad it is times how many there are. Hairs that lie side by side slide on each other, so the stiffness of a lock is the sum of theirs. A round wire with radius r has π·r⁴/4 times Young's modulus for `bend`, a third or two of that for `twist`, and π·r² times it for `stretch`.

`stretch` only has to be large. A strand that got longer by more than a hundredth under its own weight is refused: that is a rope (`tawami_rope`).

**When does hair curl?** One that is curved by nature hangs as a hook when it is heavy, and winds when it is light. Human hair winds when its radius is below 3.1 cm.

## What it doesn't do yet

- Bodies aren't asked where the many hairs are drawn. One to three points in a thousand are deeper in the head than a millimetre, by up to 5, and the skin covers them.
- Two heads don't feel each other, and hair doesn't feel cloth or sand unless you let threads touch each other (`tawami_each_other` with `tawami_hair_touches`), which is dear.
- For the wind a head is up to a cell of its grid broader on each side than it is.
- While a head turns fast a single link may be off by 1 to 4 % for a moment. The strand as a whole is off by less than 0.3 %. When all of it is jerked to 4 m/s from one frame to the next, a strand may be some hundredths longer for that frame, and with fewer small steps than it wants, more than a tenth.
- The links of strands don't touch bodies by themselves. With links of 1.75 cm on a head of 9 cm their middle is 0.4 mm deeper than their ends, and on a neck of 5.5 cm it is 0.7: a millimetre away is enough. `tawami_hair_touches` is for bodies that are thinner than that: with it a strand lies across a wall of 4 mm, and without it falls past it. For a single strand `tawami_thread` does it for each link.
- Between two points that are held further apart than it is long, a strand gets longer evenly.
- A chain of links can be flung right through a fold, which no hair can. Its shape at rest pulls the other way then, until it has swung back. Something hard that pulls it by several links in one small step does that. `tawami_steps_wanted` knows about such springs, too.
