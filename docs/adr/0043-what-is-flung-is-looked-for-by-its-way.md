# 0043 — What is flung is looked for by its way

**Status**: Accepted
**Date**: 2026-12-31

## Context

A search lists the pairs of threads, faces and points that are near enough to meet, and looks as far as the fastest point goes ([ADR 0024](0024-tiles-say-who-is-near.md)). That is right as long as most things are about as fast as each other. But when somebody pulls one corner two metres away within a frame,
or leads the edge of a cape to another place, everything is near everything: in a cloth of 1,000 points six million pairs, which took 1.6 GB and half a minute for two frames. A player can do that.

Nothing may pass through anything then either. That is promised, and looked at by a second program.

## Decision

**When something goes past a whole mesh in a small step, a search asks who can meet on the way.** Every point goes straight and evenly from where it was to where it comes to. When two parts lie side by side along x, y or z at both ends of that, they do so all the way, and can't meet. However far both fly, and
however near they are to where the other one was. All such pairs are left out.

**Tiles are asked first**, by the boxes around them at both ends, and then each thread and face by its own.

**Where a point comes to is asked twice in a small step.** At its beginning it is what the speeds say. Springs and contacts make something else of it, so then everything that lies as near as usual is listed in any case, or it would be held too late: a knot in a rope was pressed flat by 0.2 mm without that. At the
end, when all have moved, it is where they are, and only that counts.

**What it finds is good for that one step, and until something is pushed elsewhere** by more than a fifth of `w.mesh`. Then the search runs again.

**The same quick question comes before the exact one**, whether something separates two parts all the way (`src/close.cyr`). Of 1.8 million pairs that were asked in one small step, 12,000 were in each other's way. This is another way to the same answer, and changes no digit.

## Consequences

- **Positive** — The edge of a cape of 625 points is led 5 m away within a frame: that took 67 s, and takes under 3, with 28,000 pairs in place of 1.3 million. Small cloths are two to four times as fast then.
- **Positive** — Where nothing is that fast, nothing has changed: the same digits, and the same time.
- **Negative** — Worlds with such things in them end in other digits than before.
- **Negative** — It is still a thousand times as dear as an ordinary frame of that cape, which takes 2 ms, as each small step needs several searches and everything is pulled through everything. To put a figure somewhere else, `tawami_jump` is right.

## Alternatives considered

- **Each pair of tiles looks as far as the two go against each other**, as for sand on cloth. That helps when one corner flies, and not when all of a cloth is torn along.
- **Boxes around the whole way.** They overlap for everything that goes the same way one behind the other.
- **To ask crossing pairs only once**, and not for halves of the step. More of them are stopped for nothing then, clumps grow, and it took four times as long.
- **A limit for speeds**, so that nothing goes past more than a mesh. Then a cape would arrive some frames later, and what is thrown hard would be slower than it is.
