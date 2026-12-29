# 017 — Few steps make a solid soft

A solid that moves is too soft when there are too few small steps, like whatever bends ([note 006](006-too-few-steps-slow-a-bend.md)). Each cube looks for its rest as if it were alone. Its neighbours pull at the same points, and what they undo is only made good in the next small step.

**How much.** A swing takes longer by a part of x = E·h²/(ρ·l²), where h is the small step, l the side of a cube, E Young's modulus and ρ the density. Bars of cubes of a centimetre, with 0.03 to 2 for x:

| Bar | Way | Poisson's ratio | too slow by, over x |
|---|---|---|---|
| 1 cube thick | to and fro along itself | 0.3 | 0.37 to 0.49 |
| 2 | the same | 0.45 | 0.28 to 0.29 |
| 2 | the same | 0.4997 | 0.28 to 0.29 |
| 4 | the same | 0 | 0.20 to 0.26 |
| 1 | up and down | 0.3 | 0.11 to 0.13 |
| 2 | the same | 0.3 | 0.18 to 0.21 |
| 2 | the same | 0.4997 | 0.20 to 0.23 |
| 4 | the same | 0.3 | 0.20 to 0.21 |
| 2 | twisting | 0.3 | 0.13 to 0.16 |
| 4 | the same | 0.45 | 0.11 to 0.12 |

What follows from that:

- **It is the same for foam and for rubber.** Only E counts, and not how much stiffer a stuff is against a change of volume. That is what solving for the pressure buys ([ADR 0029](../adr/0029-rubbers-law-cube-by-cube.md)).
- **It is the same for slow swings and fast ones.** A long bar is as much too slow as a short one.
- **Cubes of half the size want twice the small steps.** With eight times the cubes that is sixteen times the work.
- **The fewer cubes share a point, the worse**, as the point is lighter then. That is why `tawami_steps_wanted` goes by the masses of the points: a quarter of E times the volume, times how easily they let the cube be deformed. In the table that is what is measured along a bar one cube thick, and more than what is measured anywhere else. So a solid has the mistake that was asked for, or down to a sixth of it.

**What it has learned is another matter.** After `tawami_settle` a cube brings its force along into the next small step. As with springs ([note 011](011-a-known-force-can-build-up.md)) that builds up when it is too large for the masses. Bars that were pulled to one and a half times and to twice their length, or pressed to 0.6 and 0.8, went wild when the learned stress times how easily the cube is
deformed was more than 1.2 to 3. `tawami_steps_wanted` keeps it at a half. In the cord of [the example](../examples/rubber.cyr), which carries twenty kilograms, that is 84 small steps. With 50 it flies apart while it settles.

**How long settling takes** depends on the small steps too. The same cord has 0.02 N left after twelve seconds with 100 small steps, and a millionth with 200. What a cube learns has to go through all the others, and that takes small steps, not seconds.
