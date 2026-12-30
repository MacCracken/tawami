# 0027 — At the end of a small step nothing is deeper in a body than it was

**Status**: Accepted
**Date**: 2026-12-29

## Context

Points never get into a body, whatever their speed ([ADR 0014](0014-contact-is-a-plane.md)). Threads and faces are held at their lowest place, before the springs and after them ([ADR 0015](0015-threads-and-faces-are-held.md)). That was thought to keep them within a tenth of a millimetre unless they are very fast. It doesn't: of 1,706 random worlds
that begin outside of all bodies, 14 had a thread or a face deeper than that, the worst by 2.5 mm, for two frames on the average.

There are three ways in:

- **The points come last.** While an end of a thread is in the body, that end is its lowest place, and is left to the points. Then it is put out, and the place beside it is still in. In a cloth that falls over a table this is behind three of four.
- **A thread turns so fast that its lowest place is somewhere else at once.** The first look asks for the place where it was, finds nothing, and there is no second look.
- **Two bodies, or two threads, work against each other.** What one of them puts right the other undoes, and each is asked only once.

Once in, a thread comes out slowly. It is never pushed further out than it was at the beginning of the small step, or that would give it speed ([note 002](../architecture/002-contact-adds-no-speed.md)).

## Decision

**After everything else, somebody looks** (`src/dips.cyr`). A thread or a face that is more than 0.01 mm inside, and deeper than it was at the beginning, is stopped once more at its lowest place, and then its points are. That is repeated for all that share a point with it until nothing is left.

**What twelve turns can't put right stops on its way**: its points go half as far, or a quarter, or not at all. As all of them could have stayed where they were, this comes to an end.

**With cloth on cloth, both rules take turns**, and that nothing passes through anything ([ADR 0017](0017-cloth-on-cloth.md)) has the last word. (Since [ADR 0030](0030-a-solid-touches-with-its-surface.md) neither has: what they can't agree on in five turns stays where it was.)

**It costs one look at the pairs.** How far each point is from each body at the end of a small step is what the next one begins with, so that is worked out once. The straight lines that touch the distance at the points of a patch rule nearly all pairs out, by a kernel, and the search for the lowest place of the others stops once it is certain that it isn't deep enough.

## Consequences

- **Positive** — In the same 1,706 worlds, and in 227 more in which cloth touches cloth, nothing gets deeper than 0.01 mm, at any speed. Of 1,772 threads and faces that `tests/dips.tcyr` flings at edges, a ball, a disc and into a gap, the deepest was 2.3 mm in before, and is 0.0099 mm in now. None of them wins energy.
- **Positive** — What rests is left alone: worlds in which nothing dips in keep the bits of 0.2.0.
- **Negative** — It takes time where cloth lies on something: 4 to 13 % for one thread, and with eight 0.2 to 0.3 ms at a table and nothing that can be measured where cloth touches itself as well ([speed](../development/state.md#speed)). In the air it takes none.
- **Negative** — What stops on its way loses its speed for that small step. In those worlds that happened 165 times, in 2,182 small steps in which something had to be put right.
- **Neutral** — A body that is thinner than the way of a thread in a small step can still be passed, if the thread is on the other side at the end. Points can't.

## Alternatives considered

- **The points first, then threads and faces, then the points again.** One more loop over all points in every small step, and the other two ways in stay open.
- **A second look for every fast hold.** Tried: a quarter fewer dips, not none.
- **To ask only what is fast.** Tried: with a limit of 0.1 mm in a small step, one world had a thread 1.3 mm deep. It had crept in by a little in each step.
- **To allow a thousandth of a millimetre more in each small step**, so as to ask less. That is a millimetre in a second.
