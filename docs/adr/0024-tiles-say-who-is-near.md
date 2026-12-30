# 0024 — Tiles say who is near whom, and for how long

**Status**: Accepted
**Date**: 2026-12-29

## Context

Where cloth can touch cloth, more than half of the time of one thread went into the search for what is near. It put every thread and every face into a grid of cells, and every point and thread asked the cells around it. Most of them only found their neighbours in the cloth, which can't touch them. And the search was out of date after some three small steps, because it had to count with the two fastest
points of the world going towards each other, though what lies side by side in a cloth moves nearly alike.

## Decision

**Everything is cut into tiles**: a cloth into squares of 2 × 2 meshes, all else into up to eight threads and faces that hang together. The search asks the tiles first, and there is no grid any more.

**In a smooth stretch nobody asks.** The threads in a block of 2 × 2 tiles have a mean direction along and one across, and none of them is further from it than some d. Two places that are s apart along the cloth are then at least (l − d)·s apart in space, l being the least that the two means make of a length (`src/tiles.cyr` has the proof in five sentences). Two parts of a mesh without a common point are at least as far apart along
the cloth as its triangles are high. If (l − d) times that is more than two thicknesses and three times what this small step can bring together, the block is left alone, and watched.

**A search lasts until two tiles that are near each other have moved so far against each other**, on the average and by what their points stray from it. Tiles further apart than any two have moved aren't even asked, and none is as long as the simplest bound is good enough.

**What comes out is the same.** It is only about who needn't be asked. Without smooth stretches and with the old rule for how long, all scenes have the bits that they had with the grid. With both, a search may come at another moment, and then contacts stand in another order.

## Consequences

- **Positive** — Instructions for a frame, in millions, one thread:

  | | Grid | Tiles |
  |---|---|---|
  | 32 × 32 points, falling over a table and touching itself | 927 | 632 |
  | the same, lying on the table | 497 | 415 |
  | 45 × 45 with 40 small steps, falling | 949 | 736 |
  | two of 16 × 16 on each other | 582 | 584 |

- **Positive** — In 600 random shapes a block never claimed more than was true, and up to nine tenths of it. In 400 small steps of four moving worlds nothing was nearer than the search had said, with all pairs asked.
- **Positive** — Nets with random numbers are tiled along their threads, so they are as quick as others.
- **Negative** — A crumpled cloth has few smooth stretches, and gains only from searches that last longer.
- **Neutral** — A search looks as far as before, a bit less than half a mesh. More and less were tried, as were tiles of 1 × 1 and 3 × 3 meshes, and other reserves. None was better in all scenes.

- **Neutral** — Since 0.5.0 a point in a tile of its own that is thicker than all threads and faces, as a grain of sand is, has a box larger by that, and looks further by it. Two such points are no pair here. And where there are such points, how far two tiles look for each other follows from how fast these two go, not from the fastest in the world. Elsewhere that costs more than it saves: a search lasts less long, and solids that touch took 12 % more instructions ([note 024](../architecture/024-what-carries-much-wants-small-steps.md)).

## Alternatives considered

- **Cones of normals** (Volino and Magnenat Thalmann, *Efficient self-collision detection on smoothly discretized surface animations using geometrical shape regularity*, Computer Graphics Forum 13(3), 1994). The usual way to leave out smooth stretches. It says that a surface doesn't go through itself, but not how far its parts stay apart, and a contact begins before they meet.
- **The grid, with tiles on top.** Built first. The tiles ate half of what they saved.
- **A tree of boxes.** It finds what is near as well, but says nothing about who needn't ask.
