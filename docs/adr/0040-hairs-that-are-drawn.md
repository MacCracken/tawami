# 0040 — Hairs that are drawn lie between those that move

**Status**: Accepted
**Date**: 2026-12-30

## Context

Three hundred strands are moved, and a head has a hundred thousand hairs. Drawn as they are, three hundred lines are no hair. Ten thousand ribbons of half a millimetre look like it.

Whoever draws needs rows of points with a breadth. The strands know their neighbours, how they turn about themselves, and where a parting opens. So making the many from the few belongs here, and nothing of it has to be known by who draws.

## Decision

**Each drawn hair lies between three strands**: one that it belongs to, and two of its neighbours. It takes the same part of each all the way down. `tawami_hair_sow` chooses once where hairs are, and `tawami_hair_drawn` writes in each frame that is seen where they run.

- **Evenly.** The neighbours of a strand, six at most, are sorted by the side on which they lie, so they form a fan of triangles around it. Each triangle gets hairs by its area, from sequences that fill it evenly. In a square of 3 cm there are as many as its area says, within 2.5 %. By chance it would be about 7.
- **The first few are spread as well as all**, so a far head is drawn with some of the rows, and nothing is sown again. The strands take turns in an order in which each is the furthest from those before it. When fewer are drawn each is that much broader, up to eight times.
- **A neighbour that leaves fades.** At a parting one strand falls to the left and the next to the right, and what lies between them would run right through the head. A neighbour counts in full until it is twice as far away as the roots are, and some, and no more at 3.5 times. From there on the hair goes along with its own strand.
- **What is finer than a link is laid on**: small curls, how far hairs stray, and how much they gather into locks. That has no movement of its own.
- **Smooth curves** go through the points of the strands (Catmull and Rom, 1974), with up to 16 pieces for each link.
- **Four f32s for each point**: x, y, z and how broad it is. No colour and no light, as those belong to who draws.

## Consequences

- **Positive** — 10,000 hairs with 17 points each take 2.2 ms with one thread and 0.45 with eight. It has to be done only in frames that are drawn, and only for heads that are seen.
- **Positive** — The world doesn't know about it: whether something is drawn or how changes no bit of what moves.
- **Positive** — Without fading, hairs would run up to 8 cm deep through the head, and 4 to 7 % of all points would be in it. With it 0.1 to 0.3 % are deeper than a millimetre, where nobody sees them.
- **Negative** — These can still be up to 5 mm deep: a hair lies between strands that are all outside, on a straight line, and the head is round. The roots lie 0.3 to 0.4 mm deep for that reason. Bodies aren't asked.
- **Negative** — Drawn hairs all move with their strands. A single one doesn't fly up by itself.
- **Neutral** — A strand that has no neighbours, or a row of them, has its hairs on itself or between two.
- **Neutral** — 16 bytes for each point: a near head is 2.7 MB in each frame with one piece for each link, and a far one a tenth of it.

## Alternatives considered

- **Hairs as copies of one strand**, moved aside: never through a head, but between two strands there is a gap or a seam. In games it is used for fur. What fades does it where it has to be.
- **To fade earlier**, at 1.4 and 2.4 times. That was hardly less deep (0.29 % instead of 0.33 % of the points), and the hair fell into ropes with skin between them.
- **To push drawn hairs out of the bodies.** Asking a head and a neck for each of the 170,000 points takes 12 ms with a plain loop, where the whole frame of that head takes 3.
- **To let the graphics card do it**, from the strands. That is faster and can come later, in soorat: what it needs is what `tawami_hair_sow` chooses. For now it is the same on all machines, and can be tested.
