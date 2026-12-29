# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.1.0] - 2026-12-29

The first release: a cloth that is right. Cloth, rope and chains move, touch simple bodies and each other, and come to rest where statics says they should. A cloth at rest becomes a part of a katachi model.

### Added
- The repository, from `cyrius init`, on cyrius 6.7.24.
- **Points, springs and ropes** in a world with gravity and drag (`tawami_point`, `tawami_spring`, `tawami_rope`), moved by many small steps (`tawami_frame`). A spring
  may be a rod that doesn't give way at all.
- **Settling** (`tawami_settle`): a world comes to rest exactly, because its springs learn what they have to hold ([ADR 0011](docs/adr/0011-springs-learn.md)). A hanging tape, chains
  and nets end within 1e-10 m of their formulas and of a second calculation. `tawami_unrest` says how much force is left.
- **Bending** (`tawami_bend`, `tawami_stiffen`): ropes and threads with the E·I of a beam. It is a distance and not an angle, so it doesn't work against the springs
  ([ADR 0012](docs/adr/0012-bending-is-a-distance.md)).
- **Cloth** (`tawami_cloth`, `TawamiFabric`): a piece of fabric with its mass, stretch along both threads, shear and bending in SI units. It stretches, bends and twists as the formulas for a
  strip, a beam and a plate say.
- **The exact resting place** (`tawami_rest`, in the second bundle, `dist/tawami-model.cyr`): Newton's method takes a world that has settled a little to where no force is left, 1e-13 N on a cloth, also with rods,
  very stiff strips and wrinkles, and never to a place where it would only balance ([ADR 0010](docs/adr/0010-the-resting-place.md)). It has a sparse solver of its own ([ADR 0013](docs/adr/0013-a-solver-of-its-own.md)).
  It works for what lies on bodies and on itself as well, with rubbing ([ADR 0018](docs/adr/0018-props.md)): most cloths get there, `tawami_rest` says how much force is left on the others, and no world comes out worse than it went in.
- **Bodies to touch** (`tawami_floor`, `tawami_ball`, `tawami_capsule`, `tawami_disc`, `tawami_box`), with rubbing. A point that is outside stays outside, however fast it is, contact adds no energy, and what is held doesn't creep
  ([ADR 0014](docs/adr/0014-contact-is-a-plane.md)). `tawami_thick` lets a cloth or a rope keep half its thickness away, and `tawami_pressure` says what a body carries.
- **Threads and faces touch, too** (`tawami_thread`, `tawami_face`; ropes and cloths have theirs from the start): the surface of a cloth stays out of a table's edge or a box's corner, not only its points
  ([ADR 0015](docs/adr/0015-threads-and-faces-are-held.md)).
- **Cloth on cloth** (`tawami_each_other`): cloths and ropes touch themselves and each other, with their thickness and rubbing, and nothing passes through anything, at any speed ([ADR 0017](docs/adr/0017-cloth-on-cloth.md)). Folds, heaps, stacks and
  knots come to rest.
- **A cloth in a model** (`tawami_to_katachi`, in the second bundle): a part of a [katachi](https://github.com/MacCracken/katachi) model with the triangles that touch, seen from both sides, or as thick as the fabric is, with a rim.
  Its texture follows the threads. A layer is never nearer to a body than its cloth ([ADR 0016](docs/adr/0016-a-cloth-in-a-model.md)). katachi 0.1.0 is an optional dependency, which a game never gets.
- **Whether there are enough small steps**: `tawami_steps_wanted` says how many it takes for a mistake of, say, 1 %, and `tawami_too_long` how much too long the worst spring was. A tight string that has learned its pull needs a number of its own ([note 011](docs/architecture/011-a-known-force-can-build-up.md)), which is in it.
- `tawami_energy`, `tawami_tension` and the readers of places, speeds and time.
- `scripts/gates.sh`: every check, on three targets, with the same numbers to the last digit on all of them. CI runs it.
- Seven examples: a [chain](docs/examples/chain.cyr) between two hooks, a [cloth](docs/examples/cloth.cyr) that hangs and then swings, one at its [exact place](docs/examples/rest.cyr), one on a [round table](docs/examples/table.cyr), that one as a [model](docs/examples/model.cyr), with a [guide](docs/guides/a-cloth-in-a-model.md), a [napkin](docs/examples/napkin.cyr) on a tablecloth, and katachi's [stool](docs/examples/stool.cyr) with a cloth on it.
- The [plan](docs/development/plan.md), the [roadmap](docs/development/roadmap.md) to 1.0.0, eighteen [decisions](docs/adr/README.md) and twelve
  [notes](docs/architecture/README.md) on what the code has to respect.
- `scripts/probes`: the programs that answered the four questions of M0. They are no part of the library.
