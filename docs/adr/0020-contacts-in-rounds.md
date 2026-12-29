# 0020 — Contacts are done in rounds, and each keeps its own

**Status**: Accepted
**Date**: 2026-12-29

## Context

Strips and seams ([ADR 0006](0006-strips-for-threads.md)) work because it is known from the start who is joined to whom. What touches what is not: it changes with every small step, and any place can touch any other. But contacts are most of the work where there are many, and two threads must not move the same point.

## Decision

**Contacts are done in rounds, and no two of a round have a point in common.** A new contact gets the first round that is free at all of its points, in the order of the contacts. That is what [ADR 0006](0006-strips-for-threads.md) rejected for springs, as colors. For contacts there is no other way that has the same bits for any number of threads, and there are fewer of them.

**A contact keeps its round for as long as it is there**, whatever comes and goes around it. If the rounds were given out anew in each small step, one contact more or less would change the order of all others, and an order that changes shakes what should come to rest ([note 009](../architecture/009-what-makes-contact-tremble.md)).

It holds for both kinds: threads and faces at bodies, and at each other. Points at bodies need no rounds, as each has only itself. Between threads and faces the second pass goes back the way the first came, from the last round to the first, and at bodies both go forwards, as before.

## Consequences

- **Positive** — Contact runs on all threads. Two cloths of 16 × 16 points that lie on each other have some 2,000 contacts in 29 rounds.
- **Positive** — It is no worse than one after the other: of 24 knots pulled tight, 5 stayed pressed flat, and 6 in 0.1.0 ([note 013](../architecture/013-one-knot-says-nothing.md)).
- **Negative** — A round is small, one to a hundred contacts, and the threads wait for each other after each. So contact gains less from eight threads than springs do.
- **Negative** — The numbers of every world with such contacts differ from those of 0.1.0. They are as right as before, but another run.
- **Neutral** — 62 rounds are the most, a bit for each in a word. Whoever finds none free is done alone after all others. The scenes looked at needed 44 at most.

## Alternatives considered

- **The old order, and waiting only where two contacts share a point.** The bits would have stayed as they were. But the contacts of a cloth follow each other point by point, and nearly each one shares a point with the one before.
- **Contacts by strips.** Cheap to sort, but a cloth on a table touches it in the middle strips only, and most threads would have nothing to do.
- **All at once, each with half of its force.** Needs many more passes until a stack holds still.
- **Rounds given out anew each time.** Simpler. See above.
