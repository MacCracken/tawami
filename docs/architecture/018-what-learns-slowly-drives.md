# 018 — What learns slowly drives

A ball of jelly on a level floor didn't come to rest. It rolled along by itself, at two centimetres in a second, for as long as anybody watched, although a drag took speed from it all the time.

**Where it got that from.** While a world settles, whatever holds something learns the force that it needs, slowly ([note 004](004-learning-is-slower-than-drag.md)). A ball that rolls stands on other places in each moment. Those that it leaves still know how hard they had to push, and those that it comes to don't know it yet. So it is held up more at the rear than at the front, and that pushes it on. The slower something learns, the longer is what lags behind, and
the harder it pushes.

That is no matter of contact alone. The cubes learn as well, and their stress goes on around the ball with them while it rolls. The part of it that each small step works out anew does no harm. The rest does, and with few small steps that is more ([note 017](017-few-steps-make-a-solid-soft.md)). With 40 small steps in a frame the same ball came to rest where it didn't with 20.

What follows, and what the code does:

- **A contact of a rider learns nothing slowly.** Bodies stop the riders once before the cubes have their turn, and once after them. Then the cubes see them where the body has put them, and nothing has to be known beforehand. Each small step only begins with the forces of the last one, which saves turns.
- **Solids learn at 10 for each second, and lose speed at 20**, where cloth has 2.5 and 5. What lags behind is a quarter as long then, and the drag is four times as strong. Learning still has to be half as fast as the drag, by Routh's rule. A cloth can't have that: what hangs swings slowly, and would creep to its rest.
- **Two solids learn of each other as fast as their cubes**, and so does what a floor does to a block. When they learned at the speed of cloth, some of their contacts held each other fast in a wrong place. What a cloth and a solid learn of each other goes at the speed of cloth: with 10, the cloth, whose drag is 5, would swing ever wider.

**Another one that looked like it.** The corner of a block under a cloth jumped by 0.05 mm in each small step, for ever. It was too near to the cloth, was moved apart without a force ([note 009](009-what-makes-contact-tremble.md)), and the contact beside it, which had learned to hold, took it back in the same pass. For cloth that is no matter, as its points give way. In a pair with a solid, what is too near is moved apart only when all others are done.

**How to see it**: put a round thing on a level floor, let it settle for a few seconds, and look at the speed of its middle, not at `tawami_unrest` alone. It must become smaller and smaller. If it stays the same, something drives it.
