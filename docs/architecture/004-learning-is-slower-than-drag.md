# 004 — Learning has to be slower than the drag

A spring that learns its force adds up what is missing over time. An engineer calls that integral control, and it can swing up. For a point on a spring with drag c and
learning rate r, both for each second, x″ = −c·x′ − k·x − k·r·∫x. By Routh's rule every solution dies away exactly when r < c, whatever k is.

Measured on 2026-12-28 with M0's cases, 12 seconds each, the largest distance from rest in millimetres:

| Case, small steps in a frame | No learning | r = 2.5, c = 5 | r = 10, c = 5 | r = 2.5, c = 1 |
|---|---|---|---|---|
| Tape, 5 | 20.7 | 9e-11 | 22.6 | 1.8 |
| Tape, 20 | 1.29 | 6e-12 | 6e-8 | 2e-12 |
| Strip that bends, 2 mm, 5 | 28.8 | 6.7 | flew apart | flew apart |
| Strip that bends, 2 mm, 20 | 10.8 | 0.0012 | 0.0003 | 0.47 |
| Cloth, 20 | 7.7 | 0.00003 | 0.0001 | 3.4 |

The solver has a drag of its own, which saves some cases with r > c. It is stronger for stiff and fast things, so it can't be relied on.

What follows:
- `tawami_settle` takes c ≥ 5 and r = c/2.
- A world without drag must not learn. That is why `tawami_frame` never does.
- Where even r = c/2 isn't there after some seconds, as with the finest strip and 5 steps, more steps help and a higher rate doesn't.
