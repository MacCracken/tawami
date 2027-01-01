# All calls

Every call and every record that is for programs, in the order of the modules. This page is written from the comments in the code by [`scripts/reference.sh`](../scripts/reference.sh). For a beginning, see the [guides](guides/getting-started.md).

- **An error code** is `TAWAMI_ERR_NONE` (0) or what went wrong. A world keeps its first error, and later calls do nothing then. A call that is refused changes nothing.
- **All numbers are in SI units**: metres, kilograms, seconds, newtons, pascals.
- **Places and directions** are three f64s one after the other, at an address. A turn is a quaternion x, y, z, w, of any length.
- **A point, a body and a head of hair** are numbers from 0 on. A cloth, a rope, a strand and a solid are known by the number of their first point.
- **The modules from `still` on** are only in the second bundle, `dist/tawami-model.cyr`, which needs hisab and katachi.

## error

What can go wrong, as codes and as text.

```cyrius
# Codes are append-only and never renumbered.
enum TawamiErrorCode {
    TAWAMI_ERR_NONE = 0;
    TAWAMI_ERR_MEMORY = 1;           # an allocation was refused
    TAWAMI_ERR_PLACE = 2;            # a place or a speed that is not finite, or too large
    TAWAMI_ERR_MASS = 3;             # a mass outside its range
    TAWAMI_ERR_POINT = 4;            # there is no such point, or a spring from a point to itself
    TAWAMI_ERR_SPRING = 5;           # there is no such spring, or its length or stiffness is out of range
    TAWAMI_ERR_COUNT = 6;            # too few or too many links, meshes, frames or steps
    TAWAMI_ERR_VALUE = 7;            # gravity, drag or a time that is not finite, negative or too large
    TAWAMI_ERR_LOST = 8;             # a point flew off to where no place is
    TAWAMI_ERR_BEND = 9;             # a stiffness against bending out of range, or points too close to bend
    TAWAMI_ERR_FABRIC = 10;          # a fabric with a number out of range, or with more shear than its threads allow
    TAWAMI_ERR_BODY = 11;            # a body whose size, directions or rubbing are out of range
    TAWAMI_ERR_CLOTH = 12;           # no cloth begins at this point
    TAWAMI_ERR_LAYER = 13;           # a thickness for a model, or the size of a texture, out of range
    TAWAMI_ERR_FOLD = 14;            # a cloth whose folds are too tight for such a thickness
    TAWAMI_ERR_SHAPE = 15;           # a shape that isn't closed, looks inward or goes through itself, or a bad number
    TAWAMI_ERR_SOLID = 16;           # no solid begins at this point
    TAWAMI_ERR_STUFF = 17;           # what a solid is made of has a number out of range
}
```

### `fn tawami_error_text(code): cstring`

The text for a code, in lower case and without a full stop.

## world

Points with a mass, and the world they are in.

```cyrius
# Air, in SI units (src/wind.cyr).
# - x, y, z: the wind, in m/s, the way it blows.
# - density: in kg/m³; 0 for none.
# - plate: the pressure on a face that the stream meets squarely, as a part of density/2 · speed². 1.2 for one that is
#   up to five times as long as it is wide, 2.0 for a long strip.
# - round: the same for a rope, over its diameter: 1.1.
# - skin: how the air rubs along either side of a face, and around a rope: 0.001 to 0.01, or 0.
struct TawamiAir { x: f64; y: f64; z: f64; density: f64; plate: f64; round: f64; skin: f64; }
```

```cyrius
# A world, and everything in it. What its fields are is the library's own.
struct TawamiWorld { … }
```

### `fn tawami_init(w: *TawamiWorld): i64`

Makes `w` an empty world: gravity 9.81 m/s² downward, no air, no drag, 60 frames a second with 20 small steps each.
Call it on a new record before anything else.

### `fn tawami_drop(w: *TawamiWorld): i64`

Frees everything `w` holds, ends its threads, and makes it a new, empty world.

### `fn tawami_error(w: *TawamiWorld): i64`

The first thing that went wrong with `w`, or TAWAMI_ERR_NONE.

### `fn tawami_gravity(w: *TawamiWorld, x: f64, y: f64, z: f64): i64`

Sets gravity, in m/s². An error code.

### `fn tawami_drag(w: *TawamiWorld, drag: f64): i64`

Sets the drag: speed is lost as e^(-drag·t), as if all of space were a thin syrup. From 0 to 1000. An error code.

### `fn tawami_rate(w: *TawamiWorld, frames, steps): i64`

Sets how many frames a second has, from 1 to 1000, and how many small steps a frame has, from 1 to 10000. More small
steps make a moving cloth more accurate; note 001 says how much. An error code.

### `fn tawami_time(w: *TawamiWorld): f64`

How many seconds have passed. It is counted in small steps, so it doesn't drift.

### `fn tawami_points(w: *TawamiWorld): i64`

How many points and springs there are.

### `fn tawami_springs(w: *TawamiWorld): i64`

See tawami_points.

### `fn tawami_point(w: *TawamiWorld, x: f64, y: f64, z: f64, mass: f64): i64`

Adds a point of `mass` kg at (x, y, z), at rest: its number, or -1. A mass is from 1e-12 to 1e12 kg.

### `fn tawami_hold(w: *TawamiWorld, id): i64`

Holds point `id` fast where it is, whatever pulls at it. An error code.

### `fn tawami_let_go(w: *TawamiWorld, id): i64`

Lets go of point `id`, which was held. An error code.

### `fn tawami_move(w: *TawamiWorld, id, x: f64, y: f64, z: f64): i64`

Moves point `id` to (x, y, z), held or not. Its speed stays. It is there at once, and nobody looks what is in between:
to pull something along, tawami_lead is better. An error code.

### `fn tawami_lead(w: *TawamiWorld, id, x: f64, y: f64, z: f64): i64`

Holds point `id` and leads it to (x, y, z), evenly and in a straight line within the next frame, be that one of
tawami_frame or of tawami_settle. So nothing is jerked, as it is by tawami_move, which goes all the way within one
small step: what can stay bent, does then. By the end of the frame it is there, and stays. When it is let go at once
it goes on with the speed that it had. An error code.

### `fn tawami_push(w: *TawamiWorld, id, x: f64, y: f64, z: f64): i64`

Gives point `id` a speed, in m/s. A point that is held doesn't move by it. An error code.

### `fn tawami_where(w: *TawamiWorld, id, out: *f64): i64`

Where point `id` is, into the three f64s at `out`. 1, or 0 when there is no such point; that is no error of the
world.

### `fn tawami_how_fast(w: *TawamiWorld, id, out: *f64): i64`

How fast point `id` is, in m/s, into the three f64s at `out`. 1, or 0 when there is no such point.

## crew

Several threads that work on one world.

### `fn tawami_threads(w: *TawamiWorld, count): i64`

Lets `count` threads work on this world from now on, the caller's own among them: 1 to 64. A world begins with 1.
More than there are cores is slower. What comes out has the same bits for any number. Where the system starts
fewer, those that there are do all of it. They sleep between two calls, and end with tawami_drop, or when this is
called with 1. An error code.

## spring

What holds two points together: a length and a stiffness.

### `fn tawami_spring(w: *TawamiWorld, a, b, length: f64, stiffness: f64): i64`

Joins points a and b by a spring that is at rest when they are `length` metres apart, and pulls with `stiffness`
newtons for each metre beyond that: its number, or -1. A length is from 0 to 1e6; a stiffness is above 1e-12, and
may be infinite (0x7FF0000000000000) for a rod that doesn't give way at all.

### `fn tawami_tension(w: *TawamiWorld, i): f64`

How hard spring `i` pulls its points together, in newtons; below 0 when it pushes them apart. It is the force of the
last small step. 0 when there is no such spring.

### `fn tawami_rope(w: *TawamiWorld, from: *f64, to: *f64, links, mass: f64, stretch: f64): i64`

A rope from the three f64s at `from` to those at `to`, as `links` springs in a row, 1 to 1000000: the number of its
first point, or -1. The others follow in order, links + 1 in all. `mass` is the whole rope's in kg, half a link's at
each end. `stretch` is the force in newtons that would make it twice as long, if it stayed as stiff: for a tape that
is its stiffness for a metre of width times its width.

## bend

What resists bending: along a rope or a thread, and the twist of a mesh.

### `fn tawami_bends(w: *TawamiWorld): i64`

How many bends there are.

### `fn tawami_twists(w: *TawamiWorld): i64`

How many meshes resist twist.

### `fn tawami_bend(w: *TawamiWorld, a, b, c, stiffness: f64): i64`

Makes the points a, b and c want to lie in a straight line, b in the middle: the number of the bend, or -1.
`stiffness` is that of a beam, E·I, in N·m²: the moment it takes to bend it to a radius of one metre. How far the
points are apart is taken from where they are now.

### `fn tawami_stiffen(w: *TawamiWorld, first, links, stiffness: f64): i64`

Makes a rope of `links` links, which begins with point `first`, resist bending all along: `stiffness` as in
tawami_bend. An error code.

## strand

Strands with a shape: hair, and whatever else is long, thin and curved by nature.

```cyrius
# What a strand is made of, for each metre of it.
# - mass: in kg/m.
# - bend: what it takes to bend it, E·I in N·m²: the moment for a radius of one metre.
# - twist: the same for twisting, G·J in N·m². For a round thing that keeps its volume it is 2/3 of the other.
# - stretch: the force in newtons that would make it twice as long, if it stayed as stiff: E times its section.
# - broad: how broad it is for the wind, in m; 0 for what doesn't feel it.
# - hairs: how many hairs it stands for, or 0 for what is no hair: tawami_hair_crowds goes by it.
struct TawamiFibre { mass: f64; bend: f64; twist: f64; stretch: f64; broad: f64; hairs: f64; }
```

### `fn tawami_strands(w: *TawamiWorld): i64`

How many strands there are.

### `fn tawami_fibre_hair(f: *TawamiFibre, hairs: f64): i64`

Makes `f` as many human hairs as `hairs` that lie side by side and slide on each other: each weighs 6.5 g for a
kilometre and takes 8e-9 N·m² to bend (Goldstein, Warren and Ball, 2012), twists as what keeps its volume does, and
is stretched as something that is 79 µm thick with 4 GPa. A head has some 100,000 of them. Whoever moves 300 strands
in their place gives each 333. An error code, but the world isn't asked: TAWAMI_ERR_VALUE for `hairs` that isn't
above 0.

### `fn tawami_strand(w: *TawamiWorld, places: *f64, links, f: *TawamiFibre): i64`

A strand of `links` links, 1 to 1000, through the links + 1 places at `places`, three f64s each: the number of its
first point, or -1. The others follow in order. As it lies there it is at rest when nothing pulls: with every wave and
curl that it has. No link should be turned by more than some 40 degrees against the one before it, or the shape is
only roughly that of a smooth curve. `f` says what it is made of (tawami_fibre_hair). A strand keeps its length: what
gets longer by more than a hundredth under its own weight is refused, and may be a rope.

Where the first two points are held, by tawami_hold, it is clamped there: it leaves its root as it grew. Its points
touch bodies, but its links only do so where tawami_thread tells them to. It feels the air (tawami_air) by how broad
it is, all of it as it blows at the height of its middle. Many strands on a head are made by tawami_hair.

### `fn tawami_strand_links(w: *TawamiWorld, first): i64`

How many links the strand has that begins with point `first`; 0 when there is no such strand.

### `fn tawami_strand_side(w: *TawamiWorld, first, link, out: *f64): i64`

To which side link `link` of the strand looks that begins with point `first`: a unit vector across the link that turns
with it, into the three f64s at `out`. It says how the strand is twisted, for whoever draws something flat along it.
1, or 0 when there is no such link.

### `fn tawami_strand_tension(w: *TawamiWorld, first, link): f64`

How hard link `link` of the strand that begins with point `first` pulls its points together, in newtons; below 0 when
it pushes them apart. It is the force of the last small step. 0 when there is no such link.

## hair

A head of hair: many strands that are made in one call, and whose roots go where the head goes.

### `fn tawami_hair(w: *TawamiWorld, places: *f64, strands, links, f: *TawamiFibre, away: f64): i64`

A head of hair of `strands` strands, each of `links` links: its number, or -1. At `places` are the places of the first
strand from its root on, links + 1 of three f64s each, then those of the second, and so on. As they lie there they are
at rest when nothing pulls (tawami_strand). `f` says what each strand is made of: whoever moves 300 in place of a
hundred thousand hairs gives each 333 (tawami_fibre_hair). `away` is how far their points stay away from bodies, in
metres. The first link of each is held, and is moved by tawami_hair_lead. Strands that stand for hairs feel each other
(tawami_hair_crowds).

### `fn tawami_hair_strands(w: *TawamiWorld, hair): i64`

How many strands head `hair` has; 0 when there is no such head.

### `fn tawami_hair_links(w: *TawamiWorld, hair): i64`

How many links each strand of head `hair` has; 0 when there is no such head.

### `fn tawami_hair_point(w: *TawamiWorld, hair, strand, j): i64`

The number of point j of strand `strand` of head `hair`, both from 0; j = 0 is the root. -1 when there is none. With
j = 0 it is also the number by which the strand itself is asked for (tawami_strand_side and others).

### `fn tawami_hair_touches(w: *TawamiWorld, hair): i64`

Lets the links of head `hair` touch bodies as well, and not only its points. It takes twice the time, and is for
bodies that are thin or have edges. On a head of 9 cm the middle of a link of 1.75 cm is only 0.4 mm deeper than its
ends, so there it is enough to keep the points that much further away. An error code.

### `fn tawami_hair_lead(w: *TawamiWorld, hair, at: *f64, turn: *f64): i64`

Leads head `hair`: by the end of the next frame it is where the quaternion at `turn` (four f64s: x, y, z, w; of any
length) turns it about the origin, and `at` (three f64s) moves it to from there, seen from how it was made. Evenly,
and each strand leaves the head as it grew, and turns about itself with it. As tawami_lead, it is called before each
frame in which the head moves. An error code.

This is for a head that turns on its neck, or for hair without bodies. When a figure walks, carry its world
(tawami_carry): then the head, as a body, and the hair stay where they are in it, and nothing has to be led.

### `fn tawami_hair_lead_each(w: *TawamiWorld, hair, roots: *f64): i64`

The same for a head whose skin moves: seven f64s for each strand at `roots`, where its root is by the end of the frame
and how it is turned since it was made (a quaternion x, y, z, w). An error code.

### `fn tawami_hair_jump(w: *TawamiWorld, hair, at: *f64, turn: *f64): i64`

Puts head `hair` somewhere else at once, and takes all of its hair along as it lies, moving as it did: as when a
figure appears in another place. at and turn as in tawami_hair_lead. An error code.

### `fn tawami_hair_jump_each(w: *TawamiWorld, hair, roots: *f64): i64`

The same for each root, as in tawami_hair_lead_each. An error code.

## cloth

A piece of fabric: threads along and across, and what resists shear and bending.

```cyrius
# A fabric, in SI units.
# - mass: of a square metre, in kg.
# - along and across: the force, for each metre of width, that would make it twice as long if it stayed as stiff, in
#   N/m, in the direction of either thread, while the other direction is free to give.
# - shear: the same for sliding the two threads against each other, G in N/m.
# - bend_along and bend_across: the moment, for each metre of width, that bends the one or the other thread to a
#   radius of one metre, in N·m. Against twist it resists with their geometric mean, so that a fabric with two equal
#   threads bends alike in every direction.
struct TawamiFabric { mass: f64; along: f64; across: f64; shear: f64; bend_along: f64; bend_across: f64; }
```

### `fn tawami_cloth(w: *TawamiWorld, corner: *f64, side: *f64, down: *f64, m, n, f: *TawamiFabric): i64`

Adds a piece of fabric: a rectangle whose first corner is at `corner`, with one side along `side` and the other
along `down`, all three f64s, the two at right angles. `m` meshes lie along `side` and `n` along `down`, 1 to 2000
each. Returns the number of its first point, or -1. The points follow row by row: point i of row j is that number +
j·(m + 1) + i. The threads called `along` run along `side`. Meshes should be about as long as
wide: the diagonals carry shear times the square of that ratio along the longer way, and when that is more than the
threads have, the fabric is refused.

## fabric

Fabrics that somebody measured, with their numbers in SI units, and where these come from.

```cyrius
# The fabrics, named after what they are made of, a twill as such and a plain weave not, and after the grams of a square
# metre. Append-only, and never renumbered.
enum TawamiFabricId {
    TAWAMI_POLYESTER_TWILL_135 = 1;           # F1 in the paper
    TAWAMI_POLYESTER_84 = 2;                  # F2
    TAWAMI_POLYESTER_VISCOSE_TWILL_286 = 3;   # F3
    TAWAMI_WOOL_162 = 4;                      # F4
    TAWAMI_WOOL_TWILL_179 = 5;                # F5
    TAWAMI_POLYESTER_160 = 6;                 # F6
    TAWAMI_POLYESTER_178 = 7;                 # F7
    TAWAMI_COTTON_TWILL_253 = 8;              # F8
    TAWAMI_POLYESTER_VISCOSE_367 = 9;         # F9
}
```

### `fn tawami_fabrics(): i64`

How many fabrics there are: their numbers go from 1 to this.

### `fn tawami_fabric(which, f: *TawamiFabric): i64`

The numbers of a fabric, TAWAMI_WOOL_162 for one, into `f`: 1. Or 0 when there is no such fabric; then they are all 0,
and a cloth of it is refused (TAWAMI_ERR_FABRIC).

Two of them are not as printed: the last ones of TAWAMI_POLYESTER_160 and _178. The paper has 0.3980 and 0.4440 there,
ten times as much as its other instrument would lead one to expect, and with these the paper's own correlation between
this column and how the fabrics drape, 0.916, comes out as 0.30. With a tenth of them it is 0.91.

### `fn tawami_fabric_thick(which): f64`

How thick a fabric is, in metres, or 0 when there is no such fabric: T0 of KES-F, measured under 49 Pa, as printed in
the paper's table 2. Half of it is what tawami_thick asks for.

### `fn tawami_fabric_text(which): cstring`

What a fabric is, in words, or "no such fabric".

## sheet

A sheet of metal, paper or plastic: a cloth that stays bent, drawn out or twisted when that was too much for it (src/bent.cyr, ADR 0031).

```cyrius
# What a sheet is made of, the same all over and in all directions.
# - density: kg in a cubic metre. young: its stiffness, Pa. poisson: from 0 to 0.5, from which its shear follows. thick:
#   in metres.
# - yields: the pull at which it begins to stay longer, Pa (its yield strength). It may be infinite
#   (0x7FF0000000000000), for a sheet that always springs back.
# - harden: how stiff it still is once it flows, as a part of `young`, from 0 to below 1. 0 for one that just flows;
#   metals have 0.01 to 0.1.
struct TawamiSheet { density: f64; young: f64; poisson: f64; thick: f64; yields: f64; harden: f64; }
```

### `fn tawami_sheet_fabric(f: *TawamiFabric, s: *TawamiSheet): i64`

The numbers of a fabric that acts as this sheet does while it springs back, into `f`: 1, or 0 when it is no good.
Each thread bends as a strip of its own width does, E·t³/12 for a metre. A sheet that is much wider than what bends it
resists more, by 1/(1 - poisson²), as it can't become narrower.

### `fn tawami_sheet(w: *TawamiWorld, corner: *f64, side: *f64, down: *f64, m, n, s: *TawamiSheet): i64`

Adds a sheet: like tawami_cloth in everything, corner, sides, meshes and the order of its points, but made of `s`. It
keeps half of its thickness away from what it touches. The number of its first point, or -1. What it is once it has
been bent, tawami_settle and tawami_frame find; tawami_rest takes it as it is by then, and bends nothing for good.

## tear

Cloth that parts along its threads (ADR 0033).

```cyrius
# How a cloth breaks, as laboratories measure it. along is for the threads in the direction of its `side`, across for
# those along its `down`.
# - along, across: how hard a strip of the cloth is pulled when it breaks, in N for each metre of its width (ISO 13934-1
#   gives the newtons for a strip of 5 cm: twenty times that).
# - longer_along, longer_across: how much longer it is then, as a part of its length: 0.2 for a fifth.
# - tear_along, tear_across: the force that tears it on in the trouser test (ISO 13937-2), in N, when it is the threads
#   along, or across, that part.
struct TawamiStrength {
    along: f64; across: f64; longer_along: f64; longer_across: f64; tear_along: f64; tear_across: f64;
}
```

### `fn tawami_tears(w: *TawamiWorld, cloth, s: *TawamiStrength): i64`

From now on the cloth whose first point is `cloth` can tear, and its threads become stiff before they break. A sheet
(tawami_sheet) can't, yet. An error code: TAWAMI_ERR_CLOTH when no cloth begins there, or it is a sheet or can tear
already, TAWAMI_ERR_FABRIC when a number isn't above 0.

A cloth that has torn has more points than it was laid with. Which ones belong to a mesh is what tawami_mesh says, and
tawami_torn whether that has changed.

### `fn tawami_torn(w: *TawamiWorld, cloth): i64`

How often a point of a cloth has become two since it was laid, or 0 when it can't tear. When this has changed, the
meshes have to be asked anew (tawami_mesh).

### `fn tawami_mesh(w: *TawamiWorld, cloth, i, j, ids: *i64): i64`

The points at the four corners of mesh `i` of row `j` of a cloth, into the four words at `ids`: (i, j), (i + 1, j),
(i, j + 1) and (i + 1, j + 1). 1, or 0 when there is no such mesh. That goes for any cloth and sheet, torn or not. It
is cut into two triangles, from the first corner to the last when i + j is even, and else the other way.

### `fn tawami_cut(w: *TawamiWorld, cloth, i, j, down): i64`

Cuts a cloth that can tear (tawami_tears) with scissors: at the place (i, j) of its grid, 0 to m and 0 to n, along
its `side`, or with down = 1 along its `down`. What is cut there is the threads that run the other way, and half a
mesh to either side. So for a slit, cut one place after the other. How many points have become two, or -1.

## solid

Soft solids: a lattice of cubes in any closed shape, and the shape's surface, which goes along with it.

```cyrius
# A closed surface of triangles. places: 3 f64s for each of its `corners`, in metres. faces: 3 numbers of corners for
# each of its `triangles`, counter-clockwise as seen from outside. Corners at the same place count as one, so a shape
# may have some of them several times, as a drawing needs it.
struct TawamiShape { places: *f64; corners; faces: *i64; triangles; }
```

### `fn tawami_solid(w: *TawamiWorld, s: *TawamiShape, size: f64, stuff: *TawamiStuff): i64`

Adds a soft solid of the shape `s`, where that is, at rest: the number of its first point, or -1. size: about how
long the sides of its cubes are, in metres; they become a little shorter, so that whole ones fit the shape. stuff:
what it is made of (src/rubber.cyr). The shape isn't needed afterwards, nor the stuff.

The shape has to be closed, with its triangles counter-clockwise as seen from outside, and may not go through itself
(TAWAMI_ERR_SHAPE). There may be up to a million cubes in the box around it, and 1000 along each side
(TAWAMI_ERR_COUNT). A shape is best laid with its long sides along x, y and z, as the cubes are, and then put where it
belongs with tawami_solid_put.

### `fn tawami_solid_put(w: *TawamiWorld, solid, at: *f64, side: *f64, up: *f64): i64`

Puts a solid somewhere, as a whole and at rest: what was at (0, 0, 0) in its shape comes to `at`, what went along x
goes along `side`, and what went along y along `up`. The two directions are of any length, and at right angles. An
error code.

### `fn tawami_solid_points(w: *TawamiWorld, solid): i64`

How many points the lattice of a solid has, and how many corners its shape has; 0 when there is no such solid.

### `fn tawami_solid_corners(w: *TawamiWorld, solid): i64`

See tawami_solid_points.

### `fn tawami_solid_volume(w: *TawamiWorld, solid): f64`

The volume of a solid's shape, in cubic metres, or 0.0 when there is no such solid.

### `fn tawami_solid_surface(w: *TawamiWorld, solid, to: *f64): i64`

Where the corners of a solid's shape are now, 3 f64s for each at `to`, in the shape's order: how many, or 0 when there
is no such solid. With the shape's own triangles that is the surface to draw.

## dent

What keeps a dent: solids whose cubes stay deformed when it was too much for them (ADR 0032).

### `fn tawami_solid_yields(w: *TawamiWorld, solid, yields: f64, harden: f64): i64`

From now on solid `solid` stays deformed where it is pulled, pressed or sheared too much. yields: at which pull it
begins to, in Pa: its yield strength. harden: how stiff it still is once it flows, as a part of Young's modulus,
from 0 to below 1. Soft metals, clay, wax and dough do that. An error code: TAWAMI_ERR_SOLID when there is no such
solid, TAWAMI_ERR_STUFF when a number is no good. Asked again, it changes the numbers, and the form stays.

### `fn tawami_solid_flowed(w: *TawamiWorld, solid): f64`

How much a solid has flowed since tawami_solid_yields, in the mean over its volume: 0.1 when it was pulled a tenth
longer than what is springy in it, once. To and fro counts twice. 0 when there is no such solid, or it never yields.

## rubber

What holds a soft solid together: rubber's law, cube by cube (ADR 0028, ADR 0029).

```cyrius
# What a solid is made of. density: kg in a cubic metre. young: the force that would make a bar twice as long if it
# stayed as stiff, in N for a square metre of its end (Young's modulus, Pa). poisson: by how much it becomes thinner,
# as a part of how much it becomes longer, from 0 to 0.49999 (Poisson's ratio). Near 0.5 its volume stays the same.
struct TawamiStuff { density: f64; young: f64; poisson: f64; }
```

## coat

What of a soft solid can touch: its surface, cut as finely as its cubes (ADR 0030).

### `fn tawami_solid_thick(w: *TawamiWorld, solid, far: f64): i64`

Lets all of a solid that can touch keep `far` metres away from what it touches, from 0, as it is made, to 1000: from
a body that far, and from another part twice that. An error code.

## rift

Solids that part between their cubes (ADR 0034).

### `fn tawami_solid_tears(w: *TawamiWorld, solid, s: *TawamiShape, strength: f64, takes: f64): i64`

From now on a solid can tear. s: the shape that it was made of. strength: how hard it is pulled when it breaks, in Pa.
takes: how many joules a square metre of tearing takes. An error code.

This has to come right after tawami_solid, before anything else is added to the world (else TAWAMI_ERR_SOLID): its
surface is made anew, cut along its cubes. To draw a solid that can tear, take tawami_rind_places
and the others of its kind.

### `fn tawami_solid_cut(w: *TawamiWorld, solid, blade: *f64): i64`

Cuts a solid that can tear (tawami_solid_tears) with a blade: a triangle, 3 places of 3 f64s each at `blade`, in the
shape that the solid was made from, wherever that is now. For a blade with four corners, call it twice. It goes along
the sides of the solid's cubes: two cubes part when it goes between their middles, so a slanting cut has steps. Where
it ends, the solid may go on tearing. How many points of its lattice have become two, or -1.

### `fn tawami_solid_torn(w: *TawamiWorld, solid): i64`

At how many places of its lattice a solid has parted so far, cuts included; 0 for one that can't.

### `fn tawami_rind_corners(w: *TawamiWorld, solid): i64`

How many corners and how many triangles the surface of a solid has that can tear (tawami_solid_tears): its shape's,
cut along the sides of its cubes, and what was within wherever it has parted. 0 when it can't tear: then
tawami_solid_surface is all there is. Each time that tawami_solid_torn has grown there may be more, but corners keep
their numbers.

### `fn tawami_rind_triangles(w: *TawamiWorld, solid): i64`

See tawami_rind_corners.

### `fn tawami_rind_places(w: *TawamiWorld, solid, to: *f64): i64`

Where these corners are now, 3 f64s for each at `to`: how many.

### `fn tawami_rind_homes(w: *TawamiWorld, solid, to: *f64): i64`

Where these corners were in the shape that the solid was made from, 3 f64s for each at `to`: how many. By these a
texture can be laid on what was within.

### `fn tawami_rind_faces(w: *TawamiWorld, solid, to: *i64): i64`

The triangles of that surface, 4 words for each at `to`: its three corners, counter-clockwise from outside, and which
triangle of the shape it is a piece of, or -1 for what was within. How many.

## body

The simple bodies that points can touch: floor, ball, capsule, disc and box. They stand still, unless they are moved (src/move.cyr).

### `fn tawami_bodies(w: *TawamiWorld): i64`

How many bodies there are.

### `fn tawami_floor(w: *TawamiWorld, place: *f64, up: *f64, rub: f64): i64`

Adds a floor without end: everything below the plane through `place` that is at right angles to `up` (both three
f64s). Tilted, it is a slope or a wall. `rub` is how hard a body holds back what slides on it, as a part of how hard
that presses, 0 to 1000: 0 for ice, 0.3 to 0.6 for cloth on wood. The number of the body, or -1.

### `fn tawami_ball(w: *TawamiWorld, middle: *f64, radius: f64, rub: f64): i64`

Adds a ball. `rub` as for tawami_floor. The number of the body, or -1.

### `fn tawami_capsule(w: *TawamiWorld, a: *f64, b: *f64, radius: f64, rub: f64): i64`

Adds a capsule: all that is within `radius` of the line from `a` to `b`. `rub` as for tawami_floor. The number of
the body, or -1.

### `fn tawami_disc(w: *TawamiWorld, a: *f64, b: *f64, radius: f64, rub: f64): i64`

Adds a disc, or a pillar: a round plate with the middles of its two flat sides at `a` and `b`. `rub` as for
tawami_floor. The number of the body, or -1.

### `fn tawami_box(w: *TawamiWorld, middle: *f64, right: *f64, up: *f64, deep: f64, rub: f64): i64`

Adds a box. `right` and `up` go from its middle to the middles of two sides, at right angles to each other, and
`deep` is how far it is from the middle to the third. `rub` as for tawami_floor. The number of the body, or -1.

## move

Bodies that move, and bodies that give way (ADR 0041).

```cyrius
# What a body is that gives way (tawami_body_gives), in SI units.
# - mass: in kg, more than 0. middle: where its middle of mass is, seen from its stand.
# - ease: the inverse of its inertia about that, along the axes of the world, row by row: what turns a torque in N·m
#   into how fast it begins to spin. All 0 for one that nothing turns.
# - push: a force in N and a torque in N·m about its middle that have been counted already where it is led to: what it
#   was pushed with in the last frame, for somebody who takes that for what comes. All 0 when nothing was counted.
struct TawamiGives { mass: f64; middle: f64[3]; ease: f64[9]; push: f64[6]; }
```

### `fn tawami_body_lead(w: *TawamiWorld, i, at: *f64, turn: *f64): i64`

Moves body i: within the next frame its stand goes to `at` (three f64s) and turns as the quaternion at `turn` says
(four f64s: x, y, z, w; of any length), evenly. To begin with the stand is at the origin and not turned, and the body
is as it was made, seen from there. So a ball that is made at (0, 0, 0) is led to where its middle is to be.

What touches it goes along, is pushed out of its way, and rubs on it. Call this before each frame; without it the body
stays where it is. An error code.

### `fn tawami_body_put(w: *TawamiWorld, i, at: *f64, turn: *f64): i64`

Puts body i somewhere else at once: nobody is pushed by it. What it is in then comes out slowly. at and turn as in
tawami_body_lead. An error code.

### `fn tawami_body_stand(w: *TawamiWorld, i, at: *f64, turn: *f64): i64`

Where the stand of body i is, into the three f64s at `at` and the four at `turn`. 1, or 0 when there is no such body.

### `fn tawami_body_gives(w: *TawamiWorld, i, gives: *TawamiGives): i64`

From the next frame on body i is pushed by what touches it: besides where it is led to, it is moved by these forces as
its mass has it. Say this anew before each frame, as its inertia turns along with it. gives = 0: it gives way no more.
Gravity and all else that moves it are for whoever leads it. tawami_body_gave tells what came of it. An error code.

### `fn tawami_body_gave(w: *TawamiWorld, i, out: *f64): i64`

What body i was pushed with in the last frame by all that touched it, into the six f64s at `out`: in N·s, and around
its middle in N·m·s. 1, or 0 when there is no such body or it doesn't give way.

### `fn tawami_body_gone(w: *TawamiWorld, i): i64`

Takes body i away. Its number goes to the next one that is added. An error code.

## touch

What happens where points touch bodies: they are stopped, and held back when they slide.

### `fn tawami_thick(w: *TawamiWorld, first, count, far: f64): i64`

Lets the `count` points from number `first` on keep `far` metres away from bodies: half the thickness of a cloth, or
the radius of a rope. From 0, as they are made, to 1000. Of a solid only what can touch at all does so
(tawami_solid_thick). An error code.

### `fn tawami_pressure(w: *TawamiWorld, i, out: *f64): i64`

How hard all points together press on body `i`, in newtons, into the three f64s at `out`: the force of the last
small step. 1, or 0 when there is no such body.

## skin

What lies between the points: threads and faces, and how they touch bodies.

### `fn tawami_patches(w: *TawamiWorld): i64`

How many threads and faces there are.

### `fn tawami_thread(w: *TawamiWorld, a, b): i64`

Lets the straight line between points a and b touch bodies, not only the two points. Ropes and cloths have all of
theirs from the start. An error code.

### `fn tawami_face(w: *TawamiWorld, a, b, c): i64`

Lets the inside of the triangle a, b, c touch bodies. Its three sides are threads of their own (tawami_thread). An
error code.

## close

Threads and faces that touch each other: cloth on cloth, on itself, and a rope in a knot.

### `fn tawami_each_other(w: *TawamiWorld, rub: f64): i64`

Lets threads and faces touch each other from now on, and not only bodies: a cloth itself, other cloths and ropes.
They rub with `rub`, from 0 to 1000, and keep as far apart as both are thick (tawami_thick), but at least a tenth of
a millimetre. The cloths must not go through each other to begin with. An error code.

## grain

Sand: grains as small balls that touch and rub, and don't turn (ADR 0035).

```cyrius
# What a sand is made of.
# - radius: of a grain, in metres. uneven: by how much single grains are larger or smaller, as a part of that, from 0 to
#   0.5. Without it they lie in rows, as cannonballs do. 0.1 is enough.
# - density: of the stuff, not of the heap, in kg/m³: 2650 for quartz. A heap of balls has 0.6 of it.
# - slope: how steep a heap of it stands: the tangent of that angle, 0.67 for dry sand, which is 34 degrees.
# - sticks: how hard one has to pull at it until it parts, in Pa: 0.0 when it is dry, and some hundreds for wet sand.
struct TawamiSand { radius: f64; uneven: f64; density: f64; slope: f64; sticks: f64; }
```

### `fn tawami_sand(w: *TawamiWorld, s: *TawamiSand): i64`

Tells the world of a sand: its number, for tawami_grain, or -1 with an error: TAWAMI_ERR_STUFF when a number is out
of range. A grain has 10 µm to 10 m. A slope is at most 1.6, which is 58 degrees, and no heap is flatter than 0.22:
that is how it stands without any rubbing.

### `fn tawami_grain(w: *TawamiWorld, sand, x: f64, y: f64, z: f64): i64`

Adds a grain of sand number `sand` at (x, y, z), at rest: which point it is, or -1. How large it is follows from how
many there are already, so the same calls make the same sand. A grain is a point in everything else: tawami_push
throws it, tawami_move puts it somewhere else, and tawami_where says where it is.

### `fn tawami_grains(w: *TawamiWorld): i64`

How many grains there are in the world.

### `fn tawami_grain_radius(w: *TawamiWorld, id): f64`

How large point `id` is when it is a grain, as a radius in metres; or 0.0. For who draws it.

## wind

What the air does: wind, and still air for what falls (ADR 0021).

### `fn tawami_still_air(out: *TawamiAir): i64`

Air at rest at sea level, on a day of the standard atmosphere, into `out`: 1.225 kg/m³, with the numbers of a cloth
that is no long strip, and without rubbing.

### `fn tawami_air(w: *TawamiWorld, air: *TawamiAir): i64`

Fills the world with air, the same everywhere: from now on it presses on all faces, and on all threads that are no
side of one. A rope feels it by its thickness (tawami_thick), and one without a thickness not at all. A density of 0
takes the air out again. An error code.

### `fn tawami_wind(w: *TawamiWorld, x: f64, y: f64, z: f64): i64`

Changes the wind, in m/s, and nothing else about the air. It is the same everywhere then. For a gust, call it before
each frame. An error code.

### `fn tawami_wind_at(w: *TawamiWorld, height: f64, x: f64, y: f64, z: f64): i64`

Adds what the wind is at a height, in m/s, above all heights that have one already; up to 256 of them. Between two
of them it changes evenly, and below the first and above the last it is as there. tawami_wind and tawami_air begin
anew. An error code.

### `fn tawami_wind_here(w: *TawamiWorld, height: f64, out: *f64): i64`

The wind at a height, into the three f64s at `out`. Zero in a world without air.

## carry

A world that is carried along, as by a figure that walks (ADR 0038).

### `fn tawami_carry(w: *TawamiWorld, at: *f64, turn: *f64): i64`

Carries the world: within the next frame its origin goes to `at` (three f64s) and turns as the quaternion at `turn`
says (four f64s: x, y, z, w; of any length), as somebody outside sees it, evenly. Bodies and points that are held go
along, and everything else feels it. By the end of the frame it is there, and stays. A figure that walks calls this
before each frame, with where it will be. An error code.

tawami_where and all other places are as seen from the world itself. Gravity, wind and drag stay those of the world
outside. A sleeper wakes when it is turned, or sped up by more than 0.05 m/s².

### `fn tawami_jump(w: *TawamiWorld, at: *f64, turn: *f64): i64`

Puts the world somewhere else at once, as when a figure appears in another place. Nobody in it feels anything, but
for gravity, when it is turned. at and turn as in tawami_carry. An error code.

## among

Hair among hair (ADR 0039): where strands of a head crowd they push each other apart, slow each other down, and shelter each other from the wind.

### `fn tawami_hair_crowds(w: *TawamiWorld, hair, much: f64): i64`

How hard the strands of head `hair` push each other apart where they crowd: 1.0 as the hair of a real ponytail, as
from the start, and more for hair that stands away from the head, up to 3.0: beyond that it wouldn't come to rest.
They slow each other down there as well, and shelter each other from the wind. With 0.0 they do nothing of that, and
lie in each other. Strands that don't stand for hairs (`hairs` in TawamiFibre) never do. How far its points stay away
from bodies is up to this then, and no longer to tawami_thick. An error code.

## drawn

The many hairs that are drawn (ADR 0040): between the strands that are moved lie thousands that only go along with them.

```cyrius
# How hairs look.
# - thick: how broad each is drawn at its root, in m, and tip: how much of that is left at its end.
# - gather: how much hairs gather into locks towards their ends, from 0.0 to 1.0: then each ends at its leading strand.
# - curl, pitch: small curls, how wide in m, from the middle, and how long one turn is. 0.0 and anything for none.
# - stray: how far a hair may stray from its place by its end, in m.
struct TawamiStyle { thick: f64; tip: f64; gather: f64; curl: f64; pitch: f64; stray: f64; }
```

### `fn tawami_hair_plain(out: *TawamiStyle): i64`

Hair as it is mostly drawn, into `out`: half a millimetre broad, as each stands for ten, down to a fifth of that at
its end, a little gathered, without small curls, and straying by up to 4 mm.

### `fn tawami_hair_sow(w: *TawamiWorld, hair, many, style: *TawamiStyle): i64`

Sows `many` hairs between the strands of head `hair`, 1 to 10,000,000, evenly over all of them, and says how they
look: tawami_hair_drawn draws them. The first ones of them, however few, are spread as evenly as all, so a far head
is drawn with some of them. Called again, it begins anew. An error code.

### `fn tawami_hair_drawn_points(w: *TawamiWorld, hair, parts): i64`

How many points each hair of head `hair` has when it is drawn with `parts` pieces for each link; 0 when there is no
such head.

### `fn tawami_hair_drawn(w: *TawamiWorld, hair, many, parts, out): i64`

Draws the first `many` of the hairs that have been sown on head `hair`, where they are now: into `out` for each hair
its points from the root on, tawami_hair_drawn_points of them, and for each of these four f32s: x, y, z, and how
broad it is there, in m. As graphics cards want them. `parts` is how many pieces each link is drawn with, 1 to 16: 2
for a head that is near, and 1 for one that is far. When fewer are drawn than have been sown each is that much
broader, up to eight times. How many points that are in all, or 0 when it can't be done, which is no error of the
world.

The places are those in the world, as from tawami_where. When it is carried, turn and move them as its figure.

## nap

What doesn't move sleeps, and costs nothing (ADR 0023).

### `fn tawami_sleep(w: *TawamiWorld, far: f64): i64`

What has stayed within `far` metres of one place for a second falls asleep, with all that hangs on it and touches it:
it stands still and costs nothing until something touches it or is done to it. 0.0: nothing sleeps, as in the
beginning. A millimetre is a good value for a room. An error code.

### `fn tawami_asleep(w: *TawamiWorld, id): i64`

1 when point `id` sleeps, else 0. One that is held never does.

## step

The solver: many small steps, each with one pass over the springs (ADR 0003).

### `fn tawami_frame(w: *TawamiWorld): i64`

The world moves on by one frame. An error code: TAWAMI_ERR_LOST when a point flew off.

## rest

Coming to rest, and how far a world is from it.

### `fn tawami_settle(w: *TawamiWorld, seconds: f64): i64`

Lets the world come to rest for `seconds`, from 0 to 3600: it moves on as with tawami_frame, but with a drag of at
least 5, and the springs learn what they have to hold. How well it rests is what tawami_unrest says. An error code.

### `fn tawami_unrest(w: *TawamiWorld): f64`

The largest force, in newtons, that is left on a point when all that pulls at it is added up. 0 is rest. It is
worked out from where the points are, but for springs that can't be stretched, whose force is that of the last small
step. Points that are held don't count.

### `fn tawami_energy(w: *TawamiWorld): f64`

All the energy there is, in joules: of motion, of height against gravity (0 at the origin), in the springs, and in
what is bent.
While a world moves, that of stiff springs is too high, as a mistake of a tenth of a millimetre in their length
counts for much.

## enough

Are there enough small steps? Two answers: one before anything moves, for bending, and one while it moves, for length. What has settled needs neither (src/rest.cyr).

### `fn tawami_steps_wanted(w: *TawamiWorld, part: f64): i64`

How many small steps a frame should have, so that whatever bends swings at the right pace, and no spring is too
long, both within `part`: 0.01 for one in a hundred. From 1 to 10000, and 0 for a `part` that is not above 0.

Bending is known from the start. A pass treats it as softer than it is, and the more so, the closer the points are.
For a strip whose points lie l apart, a swing takes longer by about h²·B/(ρ·l⁴) of its time, h being the small step,
B its stiffness for each metre of width and ρ its mass for each square metre (note 006 has the measurements). In
terms of a rule that is a sixth of h² times how fast its force alone would bring its points back; for the twist of a
mesh, an eighth. Lengths have to be seen first: tawami_too_long is taken from the last small step, and goes with h².
So ask again when the world has moved for a while.

The cubes of a solid are treated as too soft as well, by at most a quarter of h² times how fast one of them, alone,
would bring its points back: E·h²/(ρ·l²) of a swing's time, times 0.13 to 0.5, the more, the fewer cubes share a point
(note 017).

What a spring has learned is there from the start of a small step, along the line that it has then. With a force T
between points of mass m that lie l apart, that builds up sideways when T·h²/(m·l) is above 1 (note 011). So where
springs have learned, by tawami_settle or tawami_rest, there are at least so many small steps that it is a half. The
same goes for what cubes have learned. Grains that stick (src/grain.cyr) want as many as it takes until they carry
what they are told to. Strands (src/strand.cyr) take two steps of their own where a small step is too long for
them. When these aren't enough they are made softer, and here is how many it takes not to be.

### `fn tawami_too_long(w: *TawamiWorld): f64`

How much too long, as a part of its length, the worst spring was after the last small step: longer (or shorter) than
its own force makes it. 0.003 is 3 mm in a metre. More small steps bring it down with their square. Springs that
want to have no length don't count.

## still

The last calculation (ADR 0010): from where a world has settled to the place where nothing pulls any more.

### `fn tawami_rest(w: *TawamiWorld): f64`

Moves every point to where nothing pulls any more, near to where it is: the resting place, without the mistakes of
small steps. Time stands still meanwhile. When it goes on, the world stays there; what lies on something may creep by
some thousandths of a millimetre. Let it settle first (tawami_settle), so that it finds the folds that gravity made
and not some others; a second or two is enough.

Returns the largest force that is left on a point, in newtons, as tawami_unrest does: about 1e-11 for a cloth. -1.0
when the world has an error. Much more than that means that there is no such place, as when nothing holds a point,
or that it has not been reached. Then the world has come nearer to it, and calling this again goes on from there; or
it hasn't, and is as it was.

In a wind it is the place where a steady one holds it, if there is one: a flag that flaps has none. The air presses
by how things lie, so it is asked again each time that they have moved, up to 60 times.

Bodies, and cloths that touch each other, hold with all they have, also by rubbing. So there are many such places,
and it finds one next to where the world has settled. What isn't held up by anything yet has to fall first. This
takes longer: seconds for a few hundred points, and a minute or two for two thousand.

Soft solids and grains of sand stay where they are meanwhile, as if they were held. tawami_settle brings them to rest
as exactly as this would.

## katachi

A cloth becomes a part of a katachi model, as a single layer or with a thickness; and a part becomes a soft solid, and takes the form that this has, or a new part with all that a tear has laid open.

### `fn tawami_to_katachi(w: *TawamiWorld, cloth, m, name: cstring, material, size: f64, thick: f64): i64`

Makes a part of model `m` from the cloth that tawami_cloth returned as `cloth`, as it lies now: the part's number, or
0. It is called `name` and has the material `material`.
- size: how many metres of the cloth are one width of the texture, as in katachi_uv_box. u runs along the cloth's
  `side` and v along its `down`, by the threads, so a weave or a print bends and stretches with it. The cloth's first
  point is at (0, 0). katachi_uv_fit gives it one whole picture instead.
- thick: how thick it is, in metres, from a micrometre on: two layers, half of it to either side of the points, and a
  rim. Twice what tawami_thick got lets it lie on things exactly. Or 0.0 for a single layer, whose material then
  becomes two-sided (katachi_two_sided), as both sides can be seen.
A cloth that has torn has its vertices twice along its tears, and a rim there as well.
When it can't be made, the world says why (tawami_error), and the model has an error too, so that it isn't written
without its cloth.

### `fn tawami_from_katachi(w: *TawamiWorld, m, part, size: f64, stuff: *TawamiStuff): i64`

Adds a soft solid that has the form of part `part` of model `m`, where that is: the number of its first point, or -1
with an error. size and stuff as in tawami_solid. The part has to be closed, as katachi's own check has it. Its
corners are the solid's corners, in the same order.

### `fn tawami_into_katachi(w: *TawamiWorld, solid, m, part): i64`

Gives part `part` of model `m` the form that a solid has now. It has to be the part that the solid was made from, or
one with as many vertices in the same order. Its faces, colors and textures stay. An error code of the world.

### `fn tawami_rind_to_katachi(w: *TawamiWorld, solid, m, name: cstring, material, inside, size: f64): i64`

Makes a part of model `m` from a solid that can tear (tawami_solid_tears), as it is now, with what tears and cuts have
laid open: the part's number, or 0. It is called `name`. Its surface has the material `material`, and what was within
has `inside`. Textures lie on both as katachi_uv_box lays them, `size` metres to one width, on the shape that the
solid was made from: so they stay with the stuff wherever it goes. For the shape's own textures there is
tawami_rind_faces, which says of which triangle each piece is. When it can't be made, the world says why, and the
model has an error too.

## dravya

What a soft solid or a sheet is made of, from the materials of dravya: density, Young's modulus, Poisson's ratio and strengths, each of which has its source there.

### `fn tawami_from_dravya(stuff: *TawamiStuff, material): i64`

Fills `stuff` with the numbers of a material, such as the one that dravya_material_rubber makes. TAWAMI_ERR_STUFF, and
`stuff` as it was, when a solid can't be made of it: when its Poisson's ratio is below 0 or above 0.49999.

A stiff one wants many small steps: tawami_steps_wanted says how many, and for steel no number is enough.

### `fn tawami_sheet_from_dravya(sheet: *TawamiSheet, material, thick: f64): i64`

Fills `sheet` with the numbers of a material, for a sheet `thick` metres thick. It flows at its yield strength and
doesn't harden, as dravya has no number for that: a metal then bends a little too easily when it is bent far.
TAWAMI_ERR_STUFF, and `sheet` as it was, when none can be made of it.

What is brittle, as glass is, or tears before it flows, as rubber does, has the same strength twice in dravya. It
always springs back here.
