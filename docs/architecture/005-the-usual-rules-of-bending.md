# 005 — The usual rules of bending don't fit a net of threads

`python3 scripts/probes/bending.py` gives both tables.

**Hinges between triangles are too stiff.** The rule of Bergou and others (2006), used as it is written, on nets that are bent gently. The numbers are its energy over that of a
plate, which is 1 for a cylinder in any direction, and 4 for a dome:

| | Along a thread | At 45 degrees | A dome |
|---|---|---|---|
| Net of squares, all diagonals the same way | 3.0 | 9.0 | 6.0 |
| Net of squares, diagonals by turns | 3.0 | 4.5 | 6.0 |
| Triangles with equal sides | 3.0 | 3.0 | 4.0 |

Only with equal sides is it the same in every direction. There it acts as a plate three times as stiff, with a Poisson's ratio of −1/3. The mesh decides how stiff the cloth is, and a
number from a laboratory would mean nothing.

**Sums of places fight the springs.** a − 2b + c is 0 when three points lie in a row *and* are equally far apart. A hanging cloth is stretched more at the top, so the rule and the springs
want different things along the thread, and it takes long until each has learned what the other holds. The slowest movement along a clamped strip of 4 cm, for each second, while it settles with 20 small steps in a frame:

| Links | Springs alone | With a − 2b + c |
|---|---|---|
| 10 | −2.50 | −1.44 |
| 20 | −2.50 | −0.13 |
| 40 | −2.19 | −0.008 |

At −0.008 a mistake is halved in a minute and a half.

What follows: a rule against bending must not answer to stretching ([ADR 0012](../adr/0012-bending-is-a-distance.md)). Whoever adds one checks a cylinder in three directions, a twisted square, and a strip that hangs.
