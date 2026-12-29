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
