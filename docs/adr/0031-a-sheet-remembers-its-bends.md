# 0031 — A sheet remembers its bends, by the force and not by the length

**Status**: Accepted
**Date**: 2026-12-29

## Context

Metal, paper and plastic stay bent when they are bent too far. The plan's measure for it is a strip of steel that springs back as far as the formula says. A cloth's rules ([ADR 0012](0012-bending-is-a-distance.md)) can't do that: what resists bending wants a distance to be 0, for ever, and that distance has no side, so nothing could rest at a bend to the left and not to the right.

And there is a trap in the solver. In each small step a spring gets one pass ([ADR 0003](0003-many-small-steps.md)). After it, a stiff one is still a little too long, because others have moved its ends since. For steel that little is far more than what it yields at. Who asks the lengths what is too much, sees metal flow everywhere.

## Decision

**A sheet is a cloth of its own kind** (`tawami_sheet`), of an even stuff with a density, Young's modulus, Poisson's ratio, a thickness and a yield strength. Its threads and diagonals are ordinary springs. In place of bends and twists it has creases and meshes (`src/bent.cyr`). It touches, sleeps, feels the wind and goes into a model like any cloth.

**What is too much is asked of the forces**, in the small step that has them, and what has to give way does so in the same step.

**A crease goes by the angle, and has a side.** Its distance is l·(4·tan(q/4) + sin(q/2))/3, for a thread that turns by q between links of length l. That is l·q/2 but for a part of q⁴/1920, takes only roots and divisions, and grows faster and faster until the fold is shut. The thread that crosses says which side is up, and gets its part of the push, or a crumpled sheet would begin to turn by itself.

**A crease remembers where it turned.** A section that is bent has its outer fibres at their limit first, and takes up to one and a half times as much as by then, the deeper that goes. Going back it is elastic for twice as far, and then follows the same curve at twice its size, until it is back at its last turn. With the turns written down (up to eight), that is what a section made of fibres does, for any way of bending to and fro. The twist of a mesh follows the same law, with 1/√3 of the limit.

**Within its plane a mesh flows by the rule of von Mises**, to the nearest state that is allowed. What it flows is reckoned with the stiffness that its springs have together with the masses they move in this small step. Its springs are longer or shorter from then on.

**A part of the stiffness may be left when it flows** (`harden`), as an elastic sheet beside one that just flows. dravya has no number for it, so its materials have none.

**`tawami_lead` takes a held point to a place evenly within a frame.** `tawami_move` goes all the way in one small step, and that jerk bends a sheet by itself.

## Consequences

- **Positive** — The strip of steel, 5 mm thick and a metre long, bent evenly to 1/m, keeps 0.314/m; Gardiner's formula says 0.3125. Bent to 4/m it keeps 3.255, and by the formula 3.254. At 1/m it is bent evenly to 0.1 %, at 4/m to 1.3. Copper, brass and aluminium agree as well (`docs/examples/spring-back.cyr`).
- **Positive** — The law follows a section of fibres within 4e-6 of the first yield, for 1,000 random turns to and fro. A soft strip that is pulled to 1.8 times its limit gets longer by 0.0050424 (the law: 0.0050432), keeps 0.00324 of that, and is narrower by 0.4994 of what it is longer, so its volume stays.
- **Positive** — `tawami_rest` finds the exact rest of a sheet, bent as it is by then, as it does for a cloth.
- **Positive** — Nothing changes for cloth: all 861 numbers of the older suites are the same to the last digit.
- **Negative** — It is slower than a cloth, as it has no kernels yet: 1,024 points take 14 ms for a frame of 20 small steps with one thread, where a cloth takes 2. With eight threads it is 2.3 ms.
- **Negative** — Each way of giving way is on its own. A sheet that is pulled tight and bent at once yields sooner than here, and one that is bent both ways at once goes by each thread, not by von Mises.
- **Negative** — Threads bend as strips do, with E·t³/12. A sheet that is much wider than long resists more, by 1/(1 - ν²), as it can't become narrower, and yields later. And against pure twist this one is too stiff by 1 + ν.
- **Negative** — Metal is stiff for its weight and wants many small steps: this strip 200 in a frame. With too few it bends where it is held, and not evenly.
- **Negative** — A pull along a metal sheet that is held at both ends builds up slowly, as in a rope ([note 001](../architecture/001-finer-needs-more-steps.md)). Weights find their place quickly.
- **Negative** — A mesh goes only so far: to half as long again, or to two thirds. Beyond that it is springy. Without a bound a light sheet that was crumpled in a fuzzer was drawn out without end. Metal tears before that.
- **Neutral** — Ropes don't stay bent. A rope has no side, so it would have to remember how it is turned about itself. A narrow sheet does for a flat wire.

## Alternatives considered

- **Yielding by lengths**, as everybody does who solves for all forces at once. Here one pass is far from enough for that.
- **A hinge that yields at one moment only.** Simple, but a section takes half as much again once it is bent far. With the moment of the first yield it springs back a third too little then, and with the other one it stays straight for too long.
- **Fibres in each crease**, five or nine of them, as engineers have it. They say what happens when bending and pull come together, and that is what is missing here. But for bending alone nine fibres are off by up to 1.2 % in the moment, and by up to 15 % in what stays of a small bend, and they cost nine times as much. They can come if somebody needs them.
- **The distance of a cloth's bends, with a side.** It is l·sin(q/2), and grows ever more slowly. So the crease that has gone furthest was the easiest to bend on, and the strip folded at one place instead of bending.
- **A limit for each spring** within the plane. A strip then takes up to 58 % more than it should, as its diagonals still hold when its threads flow.
