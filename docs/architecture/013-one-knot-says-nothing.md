# 013 — One knot says nothing about an order

When contacts got a new order for the threads ([ADR 0020](../adr/0020-contacts-in-rounds.md)), one check of 634 failed: a knot in a rope of 3 mm, pulled tight, kept only 2.4 mm between its parts. It looked like the fault of the new order. It was not. The rope of 70 cm is pulled so hard that its parts are pressed into each other for a while, and whether they come
free again is a matter of luck.

Measured on 2026-12-29 with 24 ropes: 72 to 84 links, pulled by 3 to 5 mm in a frame, rubbing with 0.2 and 0.3, 40 small steps in a frame. How many had less than 2.9 mm between their parts in the end:

| Pulled until the ends are apart by, of its length | 0.1.0 | In rounds |
|---|---|---|
| 0.91, as in the check | 6 | 5 |
| 0.90 | 6 | 4 |
| 0.88 | 3 | 0 |
| 0.86 | 0 | 0 |

None went through itself. While they were pulled, nearly all were pressed below 2.9 mm for a moment, down to 0.03 mm.

**The same with the resting place.** The fuzzer `tests/held.fcyr` brings 16 random scenes to rest. In 0.1.0 all got there, and in rounds two don't. Again it was no fault: of 368 other scenes of that kind, 16 were not reached in 0.1.0 and 15 in rounds.

What follows:
- **A change of order needs a count**, as with the resting place ([note 012](012-what-keeps-a-place-from-being-found.md)). A single scene on the edge changes sides whatever is done.
- **A knot pulled very tight may stay pressed flat**, in a quarter of the cases above. More small steps help: with 80 in a frame it was 1 of the 24 at 0.91.
- When 24 programs print at the same time, their lines get mixed up, and the first count was wrong by that. Each has to write its line at once.

**How to tell a new order from a mistake.** The solver can still work through everything as 0.1.0 did: with `_TAWAMI_STRIP_WORK` in `src/plan.cyr` so large that there is one strip, `_TAWAMI_ROUNDS` in `src/rounds.cyr` at 0, so that every contact is alone and comes in its turn, `_TAWAMI_FEW` in `src/step.cyr`
so large that sums are made in one piece, and 1 cm in place of `w.mesh` in `_tawami_foresight`. Then ten scenes, with all kinds of contact, gave the bits of 0.1.0. So the whole rewrite for speed was checked against it, and what differs now is the order and nothing else. Whoever makes the solver faster can do the same with the version before.
