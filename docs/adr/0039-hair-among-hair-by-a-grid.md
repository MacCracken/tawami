# 0039 — Hair among hair, by a grid and by a measured pressure

**Status**: Accepted
**Date**: 2026-12-30

## Context

Three hundred strands stand for a hundred thousand hairs. When they don't feel each other they fall into one another: a ponytail hangs as a rope, and hair on a shoulder is a painted line. And each takes the full wind, so that a head of hair streams behind a figure that walks as if it were made of threads.

Contact of strand with strand is out of the question. 300 strands of 16 links have thousands of near pairs in each small step, and what they are is a lock, which has no surface.

How much hair resists being crowded is known. Goldstein, Warren and Ball (2012) measured how wide a ponytail of 9,500 hairs hangs, and found the pressure in it from that.

## Decision

**What strands do to each other goes by a grid** (Petrovic, Henne and Anderson, 2005), one for each head. Before each frame the points tell the corners around them how much hair they stand for and how fast it is, and hear from them what they feel. That holds for all small steps of the frame.

- **They push each other apart with the pressure of that ponytail**: P = 0.68 Pa · (√(ρ/ρ\*) − 1) above ρ\* = 84 hairs/cm², and nothing below. This is their equation, written by how dense the hair is. The force is the slope of an energy on the grid.
- **They slow each other down** at a rate of 20 for each second where they are crowded. That is about how fast the air stops a single hair, and in a head it goes along with the others.
- **They shelter each other from the wind.** It goes through the grid from corner to corner, and what hair takes of it is gone. Bodies leave nothing.
- **Hair that lies on a body has a thickness.** With that pressure a layer under its own weight is 1.275 cm · (1 − 1/(1 + L)) thick, L being its weight on each square metre over P0. That is thinner than a cell. So each strand has a fixed place in the layer, and keeps as far away from the body as the formula says for that place.

**Quadratic splines** say how much a corner has to do with a point.

**It is on for every head of hair.** `tawami_hair_crowds` says how hard they push, from 0 to 3 times as hard as the real ones.

## Consequences

- **Positive** — **A ponytail hangs as wide as the real one**, with no number adjusted to it. With 300 strands its edge is 3.14 cm out at 10 cm below the clamp, and 4.65 at 20, with 200 it is 3.03 and 4.51. Measured, and read off a figure, are 3.35 and 5.0. When they don't feel each other it is 1.3 cm all the way down. With 60 strands it is a fifth narrower than the real one.
- **Positive** — **Hair keeps its thickness.** On the ground the middle of a layer is within 3 % of where the formula has it, and over a shoulder it is 2.7 mm high instead of 0.
- **Positive** — The wind can't take more from a head than comes to it. A block of 400 strands feels 0.36 N where 0.29 come to it. Each by itself would add up to 4.6. A head that walks at 2 m/s has its hair 3 cm behind it instead of 13.
- **Positive** — It comes to rest without any drag, as what moves in it is used up by the strands themselves.
- **Neutral** — **A frame takes 21 % longer** with one thread, and with eight 25 % in still air and 31 % in the wind.
- **Negative** — What is finer than a cell isn't seen: 2.5 cm for a head of 300 strands, and 1 for 2,000. For the wind a head is up to a cell broader on each side than it is.
- **Negative** — The grid lies along the axes of the world, so the same hair in a world that is turned differs a little.
- **Negative** — Two heads don't feel each other.
- **Neutral** — Hair of three times the measured pressure still comes to rest, and of five times it doesn't. So the call takes no more than 3.

## Alternatives considered

- **The eight corners of a cell with even parts**, as usual. The force jumps where a point goes from one cell to the next, and there it trembles for ever, with 20 mm/s. With splines 0.01 are left after 15 seconds.
- **The slowing down as a force that is held for a frame**, as the rest is. A stiff strand swings to and fro within a frame, and then what should brake it drives it: 200 mm/s for ever. What the grid says now is how fast the hair around is, and each small step brakes against that.
- **To lift lying hair by the grid.** A sheet that is thinner than a cell feels the same from both sides.
- **A grid in each small step.** Five times the work, and nothing that one would see.
