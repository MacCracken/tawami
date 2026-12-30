# 0037 — A strand is solved whole, and its links have a direction

**Status**: Accepted
**Date**: 2026-12-30

## Context

Hair is wanted in games: some hundreds of strands that lead the many that are drawn. tawami's ropes keep their length by one spring after the other and only want to be straight. So they can't hold a wave, and a rope of 32
links takes 40 small steps in a frame until it isn't longer than it should be by more than 1 %. Phase 8.1 had to find the way before any of it is built.

Three things make this a real choice:

- **Length is stiff and bending is soft.** A hair stretches by a millionth under its own weight, and gravity bends it within 5 cm.
- **A shape needs a direction.** The distances between points know neither to which side a wave goes nor which way a curl winds. A small wave isn't held by them at all, as a distance hardly changes there.
- **A curl twists when it is pulled.** So how a strand twists has to be right as well, and nobody sees a twist.

A trial, `scripts/probes/hair/strands.cpp`, has all the ways below side by side, with the numbers of real hair ([note 026](../architecture/026-hair-is-stiff-in-one-thing-only.md)). What is right comes from a second calculation, `hanging.py`: the equation of a rod under its own weight, for the rods that Miller and others measured in 2014. Its shapes agree with
their figure as far as that can be read.

## Decision

**A strand is a rule of its own, and is worked out as a whole in each small step.** Its points are points of the world like any others.

- **All its lengths at once.** The links of a chain depend only on their neighbours. That is a system with three diagonals, solved from the root to the tip and back (Han and Harada, 2013). Each link remembers how hard it pulled, and the small step begins with that.
- **Each link has a direction** beside the one in which it lies: a quaternion that goes along with the link by the shortest turn. The shape at rest is the turn from one link to the next.
- **It twists as if it were at rest.** A hair is so thin that its twist settles within a third of a millisecond, so there is nothing to be moved in time (Bergou and others, 2008). One step of Newton's method finds it, again with three diagonals. The step begins with how the link has just been turning, and the forces are taken then.
- **An angle is measured as 4·tan(angle/4)**, as for creases ([ADR 0031](0031-a-sheet-remembers-its-bends.md)).
- **Bending and twist act as a force** while they are soft for the small step: below 2 for 16·h²·EI/(l³·m), with h the small step, l a link and m a point. Above it so much is added to the masses that nothing swings faster than the small step can follow. From 16 on, what is too fast is also slowed down.
- **As a last resort** a strand of which a link is off by a tenth is put right from the root on, and one with a link that turns by more than half a radian in a small step loses speed. So it is never longer than it is, whatever happens to its root.
- **Four strands at a time** in a kernel ([ADR 0026](0026-four-at-a-time-in-machine-code.md)), and the strands shared out among threads. Nobody waits for anybody.

It holds for hair and whatever else is a strand with a shape. `tawami_rope`, `tawami_bend` and all worlds without strands stay as they are.

## Consequences

Strands of 28 cm with 16 links that are curved to a radius of 2.6 cm, with 20 small steps in a frame. *Off* is how far the points are in the mean from where 2,000 small steps have them, in the first second after the root begins to move by 10 cm and to turn by 45°, which takes it 0.3 s. *Tip* is how far the end of a silicone rod of 20 cm with 20 links hangs from where it should.
The time is for 300 strands on a head with a neck, one thread, on a quiet machine:

| Way | off, mm | the same, nearly straight | tip, mm | longest strand on the turning head | ms |
|---|---|---|---|---|---|
| **This one** | **0.19** | **0.07** | **0.07** | **0.01 %** | **2.4** |
| Springs one after the other, directions as here | 14 | 2.2 | 0.9 | 0.4 % | 2.2 |
| Springs, shape by distances | 36 | 15 | 35 | 0.2 % | 1.4 |
| Follow the leader, directions as here | 25 | 8.2 | 3.3 | 0.02 % | 2.2 |
| Links with a direction, rule by rule | 13 | 9.2 | 11 | 3 % | 1.8 |
| Directions at rest, points one by one, 8 rounds | 22 | 16 | 1.6 | 0.3 % | some 10 |

- **Positive** — **Where it rests doesn't depend on the small steps.** 80 links hang at 15.264 cm with 5 in a frame, 15.265 with 2; the second calculation gives 15.248, and the silicone's own stretch adds 0.017. With links that are worked on one after the other, too few small steps give a wrong shape.
- **Positive** — **Ten small steps are enough** for 16 to 32 links: 0.7 mm off while it is thrown about. From 5 to 20 small steps the mistake falls with their square, and then more slowly.
- **Positive** — **A curl is a curl.** The theory says that the silicone rods begin to wind at 39.9 for each metre of curvature. In the trial one stays in its plane at 39 and winds at 40.
- **Positive** — It is fast. 300 strands of 16 links with 10 small steps take 1.1 ms with one thread and 0.2 with eight, 1,000 strands 0.7 with eight. Today's ropes take 5.2 and 1.8 ms for 300 strands, with 20 small steps and no shape. The library's own contact will cost more than the trial's.
- **Negative** — A rule of its own is more code: the calculation in Cyrius, its kernel, and the same for whatever looks at all rules, such as sleep, the energy and `tawami_steps_wanted`.
- **Negative** — A link must not be turned by more than some 40° at rest. A curl with a radius of 1 cm takes links of 7 mm. Tighter curls belong into what is drawn between the strands (8.5).
- **Negative** — The links know the pull of the small step before. A body that takes a load away at once is felt one small step late.
- **Negative** — Tight curls have more than one shape to rest in, in reality too. After a turn of the head a strand may lie somewhere else.
- **Neutral** — Rods 100 times as stiff as hair, torn about by their root, stay whole but may go on thrashing. They aren't hair. The fuzzer of 8.3 has to have them.
- **Neutral** — `tawami_rest` isn't needed for strands. Settling is exact.

## Alternatives considered

- **Distances to the next points but one and but two**, which the solver has. The table's third row. In a strand that is straight or in a plane they have no hold on the side to which it bends, and the wrong shape is not a matter of small steps.
- **Quaternions with an inertia, one rule after the other** (Kugelstadt and Schömer, 2016). The inertia of a link is a number that nobody knows, and the result hangs on it: from 13 mm to half a metre off. Everything gets longer, as the pull has to go through the directions.
- **Directions at rest in closed form, points one by one** (Hsu, Wang, Wu and Yuksel, 2025). That a direction has no inertia is taken from there and from Bergou. But the points still creep from link to link, the stretch has to be made soft for that, and bending and twist share one stiffness, which makes a curl too stiff or too soft.
- **Follow the leader** (Müller, Kim and Chentanez, 2012). The length is exact and costs nothing. How it moves is wrong, and stays as wrong with 40 small steps as with 10. The number that mends it best isn't the paper's 0.9 but 1.
- **Without the memory of the pull.** 13 mm off instead of 0.2, and 2 instead of 0.07 when nearly straight. Stiff strands fly apart with few small steps. Whoever pulls exactly has to know what holds already.
- **Twice the sine of half an angle**, as is usual. Its moment falls from 90° on, so a hair that is bent sharply at its root folds up. Then its twist is anybody's guess, and it trembles for ever. And it takes four times the links to hang as exactly.
- **All of bending worked out for the end of the small step.** Always steady, and it swallows motion: 7 mm off instead of 0.2.
- **A system of six numbers for each link** (Deul and others, 2018), for lengths, bending and twist at once. Not tried: bending is soft for hair, so there is little to win for five times the work.
