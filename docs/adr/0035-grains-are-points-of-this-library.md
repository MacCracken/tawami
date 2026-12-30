# 0035 — Grains are points of this library

**Status**: Accepted. It takes the place of [0009](0009-grains-stay-in-pravash.md).
**Date**: 2026-12-30

## Context

[ADR 0009](0009-grains-stay-in-pravash.md) left sand and snow to pravash, which carries grains on a grid. That suits what is computed beforehand: one step of 10,000 grains takes 40 to 70 ms there, and a frame
takes several. The sand is wanted for games. On 2026-12-30 the maintainer decided for grains as points of this library first.

The solver, bodies, cloth on cloth, sleep and threads were there. What was missing is contact between thousands of grains, each with a dozen near it that change all the time.

## Decision

**A grain is a point with a radius, that doesn't turn.** `tawami_sand` says what a sand is made of, and `tawami_grain` adds one of its grains. In everything else it is a point: it is thrown, moved, held, asked where it is, and it touches bodies
as every point does.

**Whoever makes sand says how steep it stands**, and not how its grains rub. As they don't turn they needn't be rough, and the rubbing that goes with a slope can't be looked up anywhere. It was measured with this library, for 72 heaps ([note 023](../architecture/023-what-makes-a-heap-stand.md)).

**A contact is that of ADR 0014**: a plane at the nearest place, no way further in, and Coulomb's rubbing. It keeps its whole force from one small step to the next, and is worked on once in each. When more than one four of contacts in 128 has a pair that is too deep there is a second round.

**An overlap up to a fiftieth stays.** What is deeper is brought apart slowly, without a speed.

**Contacts belong to cells.** Each belongs to the cell at the lower corner of the two in which its grains are, so two cells of one colour out of eight share no grain. Four such cells go side by side in a kernel ([ADR 0026](0026-four-at-a-time-in-machine-code.md)), and other fours on other threads. The order is
the same for any number of threads, and so are the bits.

**Only who strays looks around.** A search notes for each grain where it is and how fast. Whoever gets further from that way than 0.15 radii looks around again, alone, and what it finds goes into fours of its own. All search again when half of them have strayed, when too many have gone far from their cell, or when the search is too old.

**Grains meet cloth and solids as every point does** ([ADR 0017](0017-cloth-on-cloth.md), [ADR 0030](0030-a-solid-touches-with-its-surface.md)), once `tawami_each_other` is on: each pushes the other, and nothing gets through. In what it lies on a grain may stay as deep as in another grain. The search takes a single thick point by a larger box ([ADR 0024](0024-tiles-say-who-is-near.md)).

## Consequences

- **Positive** — A heap of sand comes to rest, to the last bit (1e-28 J), and sleeps then. It stands as steeply as was said within 5 %, for grains from 1 mm to 1 cm and 10 to 40 small steps in a frame. With grains of 5 cm it is 12 % flatter.
- **Positive** — The walls of a bin carry what they carry in a real one: from some height on the floor gets no more, however much is on top.
- **Positive** — Nothing had to be said twice: bodies, holding, sleep, threads and the last calculation work for grains as for other points.
- **Positive** — A bag of cloth carries what is in it: its rim holds the weight of all, within 0.02 % once it has settled with 60 small steps.
- **Negative** — A cloth that carries much heavier grains wants more small steps, or wide meshes ([note 024](../architecture/024-what-carries-much-wants-small-steps.md)).
- **Negative** — Tens of thousands of grains at most on a processor. A beach isn't made of them.
- **Negative** — Balls that don't turn don't roll down a slope, and a single one stays where a marble would run off.
- **Negative** — A hard hit in a cluster of grains is felt once more in the next small step, as each contact remembers it. That can be a few hundredths of the energy of motion for one frame. It doesn't build up.
- **Negative** — `tawami_rest` leaves grains where they are, as it does solids. `tawami_settle` brings them to rest.
- **Neutral** — Sand as heights over the ground, for dunes and tracks, may still come from pravash. Neither needs the other.

## Alternatives considered

- **The grid method**, here or in pravash. Too slow for a game by a factor of ten and more.
- **Balls that turn.** Three more numbers for each, half as fast again, and heaps of round balls are flatter than sand: that needs a resistance against rolling, which is one more number that nobody knows. The slope is what one sees.
- **Contacts without a memory**, as in most games. The heap melts: it was at 12 degrees after a minute where it should have stood at 30.
- **All overlaps brought apart.** What is lifted by a hair loses its hold, falls and slides. The heap never rests.
- **A little force against overlaps.** Deep beds stay right, and boil.
- **A search in every small step.** With 1,500 grains half of the time went into it.
- **Rounds of contacts by colouring each one**, as for cloth ([ADR 0020](0020-contacts-in-rounds.md)). The colours have to be found again whenever a pair is new, and that is all the time.
