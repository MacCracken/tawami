# 0041 — A body that moves sees where points would be had they gone along

**Status**: Accepted
**Date**: 2026-12-31

## Context

Until 0.6.0 all bodies stood still ([ADR 0014](0014-contact-is-a-plane.md)), and a figure that walked carried its whole world with it ([ADR 0038](0038-the-world-is-carried.md)). In a game a ball is thrown at a flag, an arm brushes along a sleeve, and a crate is dragged over a tarp. So bodies have to move, and give way to what they meet.

Contact is the largest part of this library: points, threads, faces, the surfaces of solids, grains, hair, what has dipped in, and kernels for most of it. All of it asks where something was at the beginning of a small step, how near it was to the body there, and how far it may go.

## Decision

**In a small step the body goes first.** After that each rule of contact asks where a point *would have been if it had gone along with the body*, and not where it was. How near it is to the body, which way is out, and what it has slid then are the same as for a body at rest. For each body that moves there is a row with these places, and the kernels take that row in the place of the other one.

**A body is moved by its stand**, a place and a turn, as a world is (`tawami_body_lead`). Within a frame it goes there evenly.

**What touches a body that gives way goes on together with it.** Whoever moves the body says what it weighs (`tawami_body_gives`). In each small step the forces of contact act back on it. Then the body and the points that touch it get the speed that they have in common, as two lumps of clay do that hit each other: six equations for the body, in which each point counts with its mass. What slides is pushed less by that, and so rubs less as well.

**tawami says what came of it, and moves no body by itself.** Bodies belong to impetus. It moves one for a frame, tawami says what that was pushed with (`tawami_body_gave`) and where it got to (`tawami_body_stand`), and impetus goes on from there. What was counted already can be said as well: a crate that stands on a floor of impetus's, with a cloth on it, then doesn't tremble.

**What stands still has its way.** What is squeezed between a body that moves and a floor gets into the one that moves, and comes out again when there is room. That nothing passes through itself has the last word over both.

## Consequences

- **Positive** — Nothing of contact had to be thought up anew. Worlds in which no body moves keep their bits, and take the same time.
- **Positive** — **It is as exact as standing still.** Bodies that are led about, and a world that is carried the same way in which they stand still, share nothing of how contact is worked out. Seen from outside, cloth, jelly, grains and ropes on all five kinds of bodies end at the same places, but for what rounding does (`tests/moves.tcyr`).
- **Positive** — A body passes nobody, however fast it is: a ball that is shot through a cloth with 300 m/s has nothing in it.
- **Positive** — Two that hit each other do so by the laws of impact, with any masses from a hundred to one to one to a hundred. Momentum and spin stay to the last digits, and no energy is won.
- **Negative** — With cloth that touches itself as well, both rules can't always be kept in the same small step. Of 18 shots with 2 to 20 m/s, most at 20 small steps in a frame, something was up to 1.5 mm deep in the ball in six, for one or two frames.
- **Negative** — Bodies that run into each other leave no room for what is between them. It gets into one of them by as much as there is no room, and comes out with 10 cm a second.
- **Negative** — A cloth on a body that moves takes 1.3 to 1.9 times as long as on one that stands still, measured with 100 points on a busy machine: what is felt there is found out twice in each small step.
- **Neutral** — When something has to be taken along as nothing else helps, that counts as a force, too.
- **Neutral** — Which thread is worked on first goes by how far a search looks, and so by how fast things are. That changes what comes out, also where nothing moves, as much as it always did.

## Alternatives considered

- **To move the body, and then push out what is in it.** That gives no speed, or too much, and a fast body would pass.
- **To work on speeds**, as impetus does. Then a small step would have two kinds of contact.
- **A body that is pushed once in a frame.** Tried in thought for a ball of half a kilogram on a cloth that is tight: the cloth is so stiff that the ball would be thrown back harder each time.
- **The force back on the body alone, without the common speed.** Tried: a ball a tenth as heavy as the point that it hit flew off with fifteen times the energy.
- **To let tawami move bodies by itself**, with their weight and how they spin. Then there would be two of each body, and two laws for how they hit each other.
