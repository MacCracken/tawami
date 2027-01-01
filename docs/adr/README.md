# Architecture Decision Records

Decisions about tawami — what we chose, the context, and the consequences we accept. Use these when a future reader would reasonably ask *"why did we do it this way?"*

## Conventions

- **Filename**: `NNNN-kebab-case-title.md`, zero-padded to four digits. Never renumber.
- **One decision per ADR.** If a decision supersedes a prior one, add a new ADR and set the old one's status to `Superseded by NNNN`.
- **Status lifecycle**: `Proposed` → `Accepted` → (optionally) `Superseded` or `Deprecated`.
- Use [`template.md`](template.md) as the starting point.

## ADR vs. architecture note vs. guide

| Kind | Lives in | Answers |
|---|---|---|
| ADR | `docs/adr/` | *Why did we choose X over Y?* |
| Architecture note | `docs/architecture/` | *What non-obvious constraint is true about the code?* |
| Guide | `docs/guides/` | *How do I do X?* |

## Index

| # | Decision | Plan |
|---|---|---|
| [0001](0001-a-library-of-its-own.md) | A library of its own, called tawami | D1, D2, D11 |
| [0002](0002-one-solver.md) | Cloth, rope and soft solids share one solver | D4 |
| [0003](0003-many-small-steps.md) | Many small steps, each solved once | D5 |
| [0004](0004-same-bits-and-a-stated-mistake.md) | The same bits everywhere, and a stated mistake | D6 |
| [0005](0005-measured-numbers.md) | Materials have measured numbers with a source | D7 |
| [0006](0006-strips-for-threads.md) | Strips and seams for threads | D8 |
| [0007](0007-two-bundles.md) | Two bundles: the solver, and the way to models | D9 |
| [0008](0008-the-stool-first.md) | A cloth on katachi's stool is the first use | D3 |
| [0009](0009-grains-stay-in-pravash.md) | Sand and snow stay in pravash (superseded by 0035) | D10 |
| [0010](0010-the-resting-place.md) | A last calculation finds the resting place | D12 |
| [0011](0011-springs-learn.md) | While a world settles, its springs learn what they have to hold | — |
| [0012](0012-bending-is-a-distance.md) | Bending is a distance | — |
| [0013](0013-a-solver-of-its-own.md) | The last calculation has a solver of its own | — |
| [0014](0014-contact-is-a-plane.md) | A body stops a point at the plane between them | — |
| [0015](0015-threads-and-faces-are-held.md) | Threads and faces are held where they come nearest | — |
| [0016](0016-a-cloth-in-a-model.md) | A cloth in a model has the triangles that touched, and its layers stay within its thickness | — |
| [0017](0017-cloth-on-cloth.md) | One direction that separates two parts keeps them from passing | — |
| [0018](0018-props.md) | What holds a cloth up is a prop, which learns its force | — |
| [0019](0019-a-crew-that-waits-for-tasks.md) | The threads wait for tasks, not for each other | — |
| [0020](0020-contacts-in-rounds.md) | Contacts are done in rounds, and each keeps its own | — |
| [0021](0021-the-air-meets-plates.md) | The air meets each face as a flat plate, and each free thread as a cylinder | — |
| [0022](0022-packs-for-the-last-calculation.md) | The last calculation works in packs, along the branches of a tree | — |
| [0023](0023-what-touches-sleeps-together.md) | What hangs together and touches sleeps and wakes together | — |
| [0024](0024-tiles-say-who-is-near.md) | Tiles say who is near whom, and for how long | — |
| [0025](0025-each-number-from-the-right-instrument.md) | Nine fabrics from one paper, each number from the instrument that measures what it means | D7 |
| [0026](0026-four-at-a-time-in-machine-code.md) | The hottest loops do four things at a time, in machine code | D8 |
| [0027](0027-nothing-dips-in.md) | At the end of a small step nothing is deeper in a body than it was | — |
| [0028](0028-cubes-not-tetrahedra.md) | A solid is a lattice of cubes, not of tetrahedra | — |
| [0029](0029-rubbers-law-cube-by-cube.md) | Rubber's law, solved for one cube at a time | — |
| [0030](0030-a-solid-touches-with-its-surface.md) | A solid touches with its surface, and its corners ride on the cubes | — |
| [0031](0031-a-sheet-remembers-its-bends.md) | A sheet remembers its bends, by the force and not by the length | — |
| [0032](0032-a-cube-takes-on-a-form.md) | A cube that can't take more takes on another form | — |
| [0033](0033-a-tear-goes-by-energy.md) | A tear goes by energy, and runs between the meshes | — |
| [0034](0034-a-solid-tears-between-its-cubes.md) | A solid tears between its cubes, and its surface is cut open with it | — |
| [0035](0035-grains-are-points-of-this-library.md) | Grains are points of this library | D10 |
| [0036](0036-what-has-touched-may-hold.md) | What has touched may hold: wet sand and snow | — |
| [0037](0037-a-strand-is-solved-whole.md) | A strand is solved whole, and its links have a direction | — |
| [0038](0038-the-world-is-carried.md) | The world is carried along with a figure | — |
| [0039](0039-hair-among-hair-by-a-grid.md) | Hair among hair, by a grid and by a measured pressure | — |
| [0040](0040-hairs-that-are-drawn.md) | Hairs that are drawn lie between those that move | — |
| [0041](0041-a-body-sees-who-goes-along.md) | A body that moves sees where points would be had they gone along | — |
| [0042](0042-a-world-for-each-cloth.md) | In kiran each cloth has a world of its own, and impetus goes first | — |
| [0043](0043-what-is-flung-is-looked-for-by-its-way.md) | What is flung is looked for by its way, not by how far it goes | — |
