# 0029 — Rubber's law, solved for one cube at a time

**Status**: Accepted
**Date**: 2026-12-29

## Context

[ADR 0028](0028-cubes-not-tetrahedra.md) has the lattice. What is missing is what holds it together: a law that says which force a deformed cube has, and a way to follow it in the solver, which goes from rule to rule and never sees the whole ([ADR 0002](0002-one-solver.md), [0003](0003-many-small-steps.md)).

Three things make that hard. Rubber resists a change of its volume some 1,700 times as much as one of its shape, so what is right for the one is far too weak or too strong for the other. A game throws a solid at a wall, and then a cube may be flat or inside out for a moment: it has to find back. And resting places have to be exact, as they are for cloth ([ADR 0010](0010-the-resting-place.md), [0011](0011-springs-learn.md)).

## Decision

**The law is that of Neo and Hooke, with the change of volume as Ciarlet and Geymonat have it**: G/2·(|F|² - 3) + λ/4·(J² - 1) - (λ/2 + G)·ln J joules for a cubic metre, where F says how a cube is deformed in the mean, and J is its volume over what it was. G and λ follow from Young's modulus and Poisson's ratio, from 0 to 0.49999. For small deformations it is Hooke's law. For rubber that is
pulled it is the formula of the textbooks.

**Below a tenth of its volume a cube goes on with the stiffness that it has there.** The logarithm would be without end at 0, and has no value beyond.

**The four ways to buckle go by the directions of the cube**, turned as it is. In the plane of a pattern the resistance is 4·(1 + ν)/(3·(1 + ν²)) times G. That follows from a beam that is bent: energy of a beam, less what the mean of F has of it. For rubber it is 1.6, the number that the trial of ADR 0028 had found. Out of the plane it is 0.3 from the same trial. A cube that is hardly filled
gets at least 3 % of a full one's.

**A cube solves its own equations in one go, as if it were alone with the masses of its points.** The change of its force is taken as that of plain elastic stuff which is turned like the cube is, plus a pressure along the slope of J. In the directions in which the masses move by themselves this comes apart into nine equations by twos, and the pressure is one more unknown. So it doesn't matter
how stiff the stuff is, nor how much stiffer against a change of volume. No cube changes by more than some fifth of its size in a small step.

**Nothing in it makes a cube spin.** What one round leaves of a moment is taken out along the ways in which the turn of a cube depends on F.

**It learns like a spring**, by `tawami_settle`: six numbers for the law, that give the force with F, however the cube is turned by then, and one for each way to buckle. `tawami_rest` leaves solids as they are.

## Consequences

- **Positive** — It is right where there is a formula or a second calculation, a program with nothing of tawami in it, which finds the place by Newton's method on the energy (`scripts/probes/solid.py`). A bar that sticks out rests within 1e-10 m of its place, for rubber, jelly and foam. A block that is pulled to 1.8 times its length, or pressed to 0.5, needs the law's force within
  2e-5. A pad of rubber, 2 cm thick and wide, between two plates needs 266.0440 N to become a tenth flatter, by both. A bar swings as a beam does, and sound runs through it within 0.3 % of its speed.
- **Positive** — What is crushed finds back. Of 1,200 blocks whose points were moved at random, from foam to rubber and from 1 kPa to 4 MPa, all 700 that were moved by up to 1.4 cubes had their form again after four seconds, and none flew off.
- **Positive** — It is fast enough: with the kernels ([ADR 0026](0026-four-at-a-time-in-machine-code.md)) a cube takes 0.15 µs in a small step. For 1,000 cubes that is 3 ms a frame with one thread, 0.9 with eight.
- **Negative** — Stiff stuff wants many small steps. With too few it is too soft, by a part that is known before ([note 017](../architecture/017-few-steps-make-a-solid-soft.md)): `tawami_steps_wanted` counts it in. In cubes of a centimetre jelly wants 85 for a mistake of 1 %, and rubber 765. What rests is right all the same.
- **Negative** — A solid that is scrambled by more than one and a half cubes may stay wrong: 26 of 500 did. A cube inside out and its neighbours can agree on a form that isn't the right one.
- **Negative** — A bar that is one cube thick, held at both ends as wide as it was, twists by itself when it is pulled: rubber from 1.2 to 1.4 times its length on, foam from 1.4 to 1.6. The law goes by the mean of F, which looks thinner in a twisted cube than its sides are, and where the ends keep the bar from becoming thinner, that is a gain. With two cubes across it begins at 2 times the length for rubber
  and at 3 for foam, beyond where the law itself is good; with three it wasn't seen at these lengths.
- **Negative** — A solid that spins loses the part (ω·h)² of its spin in each small step. At one turn in a second and 20 small steps, that is 3 % in a second.
- **Neutral** — Without a kernel, on aarch64 and old processors, it takes 14 times as long. The loops in Cyrius are written out for that reason.
- **Neutral** — dravya's numbers come in through `tawami_from_dravya`, in the second bundle. It reads three numbers and calls nothing, so the bundle compiles without dravya.

## Alternatives considered

- **Two rules for each cube, one for shape and one for volume**, as Macklin and Müller have it (2021). Each undoes a part of what the other did, and the more, the less the stuff gives way in its volume. Solved together, there is nothing to undo.
- **Their form of the energy**, which has no logarithm (after Smith, de Goes and Kim 2018). It was built first. Foam with a Poisson's ratio near 0 can be pressed to nothing there without any resistance, and cubes that were flat stayed flat.
- **The pressure of the small step before, kept as a known number.** Unstable as soon as others had pressed the cube in between.
- **Buckling measured against F** and not against its turn. The resistance disappears for a cube that is flat, just when it is needed.
- **A term against that twist.** What the mean leaves out can be worked out, 4·far²/l² of a side's pull for a twist by `far`, and with it a smallest eigenvalue of the stiffness that fell below 0 grows with the stretch, as in a string that is pulled tight. But it may only count where a side is pulled. By the pressure that can't be told: rubber changes its volume by a thousandth and is out of it, and in
  the solver the swings between the two grew without end. Without that condition what is squeezed becomes unstable. More resistance against buckling in all that is drawn out, by the sum of squares of F, works as well, but takes some 40 times that sum for rubber, and then the patterns of a bar that is a tenth longer would resist a third too much. So bars of two cubes would pay for those of one.
- **A full system of equations for the whole solid**, as an engineer has it. It would need far fewer small steps for rubber, and a decomposition in each. It doesn't fit a solver in which cloth, rope and contact take turns. If stiff solids are wanted in real time one day, impetus moves them as rigid.
