# 024 — What carries much wants small steps

A cloth that carries sand weighs a fiftieth of what lies on it. Measured on 2026-12-30: a cloth of 8 cm with meshes of a centimetre, held all around, and nine balls on it, each so many times as heavy as a point of the cloth. How fast the fastest is in the third second, in m/s:

| Small steps in a frame | 10 times | 50 | 200 | 1,000 |
|---|---|---|---|---|
| 5 | 0.4 | thrown out | thrown out | |
| 10 | 0.3 | 1.4 | thrown out | |
| 20 | 0.2 | 1.2 | 3.0 | thrown out |
| 40 | 0.0 | 0.8 | 2.2 | 6.4 |

**In a small step a light point only gets the push that stops itself.** The ball sinks in until the threads have stretched far enough, and then it is thrown up. That goes wrong once a ball weighs more than about the square of the number of small steps times what a point does. It is as old as contact here, and has nothing to do with sand.

**`tawami_steps_wanted(&w, 0.1)` knows it**, as it looks at how much too long the threads are. It says 14 for 50 times, some 30 to 50 for 200, and 50 to 60 for 1,000. Ask while the load lies there. **Wider meshes help most**: twice as wide ones have points four times as heavy, and half as many small steps do.

**What was tried and doesn't help.**

1. *Threads and contacts that learn while the world moves*, as they do when it settles. A flat cloth with 60 balls was ten times calmer. A bag was calm for a second, and then burst out by millimetres every few seconds: what is learned over half a second is wrong as soon as a ball has moved.
2. *Threads that remember all of their force*, as grains do. With 20 small steps it flies apart, and with 60 it moves five times as much as without. A grain's contact can only push, and stands across the way it is pushed. A tight, light thread turns within the small step that its force was meant for ([note 011](011-a-known-force-can-build-up.md)).
3. *Half of a grain's mass on the points that carry it*, given back after each small step with the speed that it has. Nothing gets lost, and nothing gets better.

**A grain is let lie, as it is on other grains.** It may be in a cloth or a solid by a fiftieth of how far it keeps from it. When everything was lifted out, 30 grains on jelly went on creeping with 1e-8 J. Now they rest with 1e-21.

**One thickness for the whole world is too much.** The search looked for everything within the largest thickness that there is. With grains of 5 mm that was a mesh of the cloth, so each thread looked at all its neighbours: 32,000 pairs, 1,000 of them with grains. Now a single thick point has a larger box, by what it is thicker, and the rest goes by its own thickness: 480 pairs. How far two parts look for each other follows from how fast these two go, as long as there are such points. A search that was made while something was very fast is made again once that is over.
