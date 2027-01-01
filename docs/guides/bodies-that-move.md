# Bodies that move

Floors, balls, capsules, discs and boxes stand where they are made, until you lead them somewhere else. What touches them goes along, is pushed out of their way, and pushes them back if you like ([ADR 0041](../adr/0041-a-body-sees-who-goes-along.md)).

## Leading one

Make the body around the origin, as it is when it isn't turned. Then say before each frame where that origin is to be at its end, and how it is turned, as a quaternion (x, y, z, w):

```cyrius
var ball = tawami_ball(&w, &origin, 0.11, 0.4);          # origin: 0, 0, 0
tawami_body_put(&w, ball, &at, &turn);                   # at once: where it begins
...
tawami_body_lead(&w, ball, &at, &turn);                  # before each frame: where it will be
tawami_frame(&w);
```

Within the frame it goes there evenly. Without a call it stays. It may be as fast as it likes: nothing gets past it. `tawami_body_gone` takes a body away, and the next one that is made gets its number.

When a whole figure walks, it is still better to carry its world ([hair](hair.md#the-figure-walks)), and to lead only what moves against the rest of it, such as an arm.

## One that is pushed back

A ball that is thrown into a sheet is caught by it. How a ball flies is for [impetus](https://github.com/MacCracken/impetus), or for you; tawami says what it was pushed with:

```cyrius
var g: TawamiGives;
memset(&g, 0, sizeof(TawamiGives));
g.mass = 0.43;                                           # kg
for (var k = 0; k < 3; k = k + 1) { g.ease[4 * k] = 1.0 / (0.4 * 0.43 * 0.11 * 0.11); }    # one over its inertia

tawami_body_lead(&w, ball, &at, &turn);                  # where it would get to without the flag
tawami_body_gives(&w, ball, &g);
tawami_frame(&w);
tawami_body_gave(&w, ball, &got);                        # N·s along x, y, z, and N·m·s around its middle
tawami_body_stand(&w, ball, &at, &turn);                 # where it has got to
```

Afterwards its speed is that of before and `got` over its mass. The [whole program](../examples/thrown.cyr) throws a football into a sheet.

`ease` is the inverse of the inertia about the middle of mass, along the axes of the world, so say it anew before each frame. All 0 is a body that nothing turns. `middle` is where the middle of mass is, seen from the origin in which the body was made.

**For what lies or stands**, give `push`: the force and the torque of the last frame, which are `got` over how long a frame is. Then count them yourself where you work out where the body goes. tawami takes off what was counted. A crate on a floor with a cloth on it rests that way; without it, the cloth would press it down by a hair in each frame, and the floor lift it again. For something that flies, leave `push` at 0.

## What to expect

- **Light and heavy** go together, in any proportion. What touches a body goes on with its speed, as nothing bounces.
- **Rubbing** is Coulomb's: a plate that speeds up with less than `rub` · 9.81 m/s² takes along what lies on it.
- **Cloth that touches itself** has to keep two rules at once. A ball with 8 m/s and more may be a millimetre deep in it for a frame; more small steps help.
- **Between two bodies** that run into each other there is no room. What is there gets into one of them, never into one that stands still, and comes out again. Only a soft solid under something very fast may: with a plate that comes down with 20 m/s lumps were up to 3 cm deep in the floor, and 1 cm however many small steps there were.
- **Something that should be somewhere else** isn't led there. Leading a cloth by its edge takes all of it along, past everything in between, and when that is 5 m within a frame, the frame takes seconds. When a figure appears in another place, `tawami_jump` puts its world there, and `tawami_hair_jump` its hair.
- **Who sleeps** wakes when a body moves by more than a ten-thousandth of a millimetre in a frame.
