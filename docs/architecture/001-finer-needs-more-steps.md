# 001 — A finer cloth needs more steps

One pass over the springs carries a push from each point to the next. In a finer cloth a push has more points to go through, and bending grows stiffer with the
third power of how close they are. So with the same number of small steps, **a finer cloth is further from the truth, not closer**.

Measured on 2026-12-28 with a strip of 4 cm that bends under its own weight (150 g/m², 5e-6 N·m), 20 small steps in a frame of 1/60 s: 0.09 mm off with points
8 mm apart, 1.6 mm with 4 mm, 10.8 mm with 2 mm. The strip looks smooth in all three cases.

Once there are enough steps, four times as many make the mistake sixteen times smaller, and halving the distance makes it about twenty times larger. Before that,
neither holds. `scripts/probes/order.py` shows both.

**At rest this is mended since phase 1.1**: while a world settles, its springs learn what they have to hold ([ADR 0011](../adr/0011-springs-learn.md)), and the mistake goes away, if the steps are short enough for the
wrinkles ([note 007](007-wrinkles-need-short-steps-to-rest.md)). It holds for everything that moves: a flag, a skirt, a rope that swings. How many steps are enough is what `tawami_steps_wanted` says ([note 006](006-too-few-steps-slow-a-bend.md)).

For a rope of n links that hangs, the mistake is g·h²·n(n − 1)/2, h being the small step (all points equally heavy, the springs taken from the top). It doesn't depend on the
stiffness.

What follows:
- A statement about the mistake names the distance of the points.
- Two runs with different numbers of steps show whether "enough" is reached: the difference has to shrink sixteen times when the steps grow four times.
- A test with a hanging tape alone is worthless for a cloth. The tape was the first test, and the method passed it at once.
