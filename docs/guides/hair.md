# Hair, and other strands with a shape

A strand is a long thin thing that has a shape of its own: a hair with its waves, a lock, a wire, a blade of grass. It bends, twists and springs back as a beam does, and keeps its length. [A lock of hair](../examples/curl.cyr) is a whole program.

```cyrius
var hair: TawamiFibre;
tawami_fibre_hair(&hair, 333.0);                         # 333 human hairs side by side, that move as one

var first = tawami_strand(&w, &places, 16, &hair);       # through 17 places: as it is when nothing pulls
tawami_hold(&w, first);                                  # its first link is held: it leaves the head as it grew
tawami_hold(&w, first + 1);
tawami_thick(&w, first, 17, 0.0005);                     # and stays half a millimetre away from bodies
```

**The places are its shape at rest**, with every wave and curl. When it begins to move it hangs down from there. Its points are points like any others: `tawami_where` says where they are, and `tawami_hold`, `tawami_lead`, `tawami_push` and `tawami_thick` work on them. `first` stands for the strand in the calls below.

| | |
|---|---|
| `tawami_strand_tension(&w, first, link)` | how hard a link pulls, in newtons. The first free one carries the rest |
| `tawami_strand_side(&w, first, link, &out)` | to which side a link looks: a unit vector across it, which turns with it. For whoever draws something flat along it |
| `tawami_strand_links(&w, first)`, `tawami_strands(&w)` | how many links it has, and how many strands there are |

When the head moves, lead both held points in each frame:

```cyrius
tawami_lead(&w, first, x, y, z);                         # where the root is at the end of the frame
tawami_lead(&w, first + 1, x + l * dx, y + l * dy, z + l * dz);
```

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

| | kg/m | bend, N·m² | twist, N·m² | stretch, N |
|---|---|---|---|---|
| one human hair | 6.5e-6 | 8e-9 | 5.3e-9 | 19.6 |

That is what `tawami_fibre_hair` gives, times how many there are. Hairs that lie side by side slide on each other, so the stiffness of a lock is the sum of theirs. A round wire with radius r has π·r⁴/4 times Young's modulus for `bend`, a third or two of that for `twist`, and π·r² times it for `stretch`.

`stretch` only has to be large. A strand that got longer by more than a hundredth under its own weight is refused: that is a rope (`tawami_rope`).

**When does hair curl?** One that is curved by nature hangs as a hook when it is heavy, and winds when it is light. Human hair winds when its radius is below 3.1 cm.

## What it doesn't do yet

- While a head turns fast a single link may be off by 1 to 4 % for a moment. The strand as a whole is off by less than 0.2 %.
- Its points touch bodies, its links don't: with links of 1.75 cm on a head of 9 cm that is 0.4 mm. Where something is thin or sharp, call `tawami_thread` for each link: with that a strand lies across a wall of 4 mm, and without it falls past it.
- It feels no wind, and strands don't feel each other. Both come with the next phases of the [roadmap](../development/roadmap.md).
- A held root goes along with its link by the shortest turn. A head that turns about the hair's own direction doesn't twist it.
- Between two points that are held further apart than it is long, it gets longer evenly.
- A chain of links can be flung right through a fold, which no hair can. Its shape at rest pulls the other way then, until it has swung back. Something hard that pulls it by several links in one small step does that. `tawami_steps_wanted` knows about such springs, too.
