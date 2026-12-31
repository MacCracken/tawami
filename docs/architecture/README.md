# Architecture notes

Non-obvious constraints, quirks, and invariants that a reader cannot derive from the code alone. Numbered chronologically — never renumber.

Not decisions (those live in [`../adr/`](../adr/)) and not guides (those live in [`../guides/`](../guides/)). An item here describes *how the world is*, not *what we chose* or *how to do something*.

## Items

| # | Note | What it affects |
|---|---|---|
| [001](001-finer-needs-more-steps.md) | A finer cloth needs more steps | every number of steps |
| [002](002-contact-adds-no-speed.md) | Contact must not add speed | contact |
| [003](003-same-bits-for-free.md) | Five operations are the same everywhere | the inner loop |
| [004](004-learning-is-slower-than-drag.md) | Learning has to be slower than the drag | settling, and whoever wants to learn while moving |
| [005](005-the-usual-rules-of-bending.md) | The usual rules of bending don't fit a net of threads | every rule against bending |
| [006](006-too-few-steps-slow-a-bend.md) | Too few small steps make a bend swing slowly | every number of steps, for what moves |
| [007](007-wrinkles-need-short-steps-to-rest.md) | Wrinkles come to rest only when the small steps are short enough | settling a cloth |
| [008](008-between-two-bodies.md) | Between two bodies | contact with more than one body, and later of a cloth with itself |
| [009](009-what-makes-contact-tremble.md) | What makes contact tremble | the order of a small step, and every contact |
| [010](010-rubbing-needs-a-memory.md) | Rubbing needs a memory, and a hair is always brought out with a force | every contact, and what `tawami_unrest` says |
| [011](011-a-known-force-can-build-up.md) | A known force can build up | light, tight strings, and `tawami_steps_wanted` |
| [012](012-what-keeps-a-place-from-being-found.md) | What keeps a resting place with contact from being found | `tawami_rest`, and every change to it |
| [013](013-one-knot-says-nothing.md) | One knot says nothing about an order | every change of the order in a small step, and every change for speed |
| [014](014-what-flaps-has-no-rest.md) | What flaps has no rest | settling and `tawami_rest` in a wind |
| [015](015-how-far-a-drape-can-be-foretold.md) | How far a drape can be foretold | the choice of a fabric's numbers, and how fine a net has to be |
| [016](016-what-a-kernel-counts-on.md) | What a kernel counts on | `src/fours.cyr` and `src/more.cyr`, the records it reads, and every list in fours |
| [017](017-few-steps-make-a-solid-soft.md) | Few steps make a solid soft | solids, and `tawami_steps_wanted` |
| [018](018-what-learns-slowly-drives.md) | What learns slowly drives | settling whatever can roll, and everything that learns |
| [019](019-too-much-is-a-force.md) | Too much is a force | whatever yields, and every program that moves a sheet |
| [020](020-a-force-that-is-cut-off.md) | A force that is cut off lets things through | solids that yield, and whatever else is stopped by a force with a limit |
| [021](021-forces-are-right-before-lengths-are.md) | Forces are right before lengths are | whatever judges by the state after a small step, and whatever changes rules in the middle of a frame |
| [022](022-what-has-just-parted-isnt-apart.md) | What has just parted isn't apart | whatever comes into the world while things touch, and whatever moves things without a speed |
| [023](023-what-makes-a-heap-stand.md) | What makes a heap stand | sand, and whatever lies in many layers |
| [024](024-what-carries-much-wants-small-steps.md) | What carries much wants small steps | cloth, sheets and solids with something heavy on them |
| [025](025-how-grains-hold-together.md) | How grains hold together | wet sand, snow, and whatever holds by many contacts |
| [026](026-hair-is-stiff-in-one-thing-only.md) | Hair is stiff in one thing only | strands, and every long thin thing |
| [027](027-what-a-grid-sees.md) | What a grid sees, and what it can't | heads of hair, and whatever else is told by a grid |
