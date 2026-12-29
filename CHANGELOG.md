# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.1.0] - Unreleased

### Added
- The repository, from `cyrius init`, on cyrius 6.7.24.
- **Points, springs and ropes** in a world with gravity and drag (`tawami_point`, `tawami_spring`, `tawami_rope`), moved by many small steps (`tawami_frame`). A spring
  may be a rod that doesn't give way at all.
- **Settling** (`tawami_settle`): a world comes to rest exactly, because its springs learn what they have to hold ([ADR 0011](docs/adr/0011-springs-learn.md)). A hanging tape, chains
  and nets end within 1e-10 m of their formulas and of a second calculation. `tawami_unrest` says how much force is left.
- `tawami_energy`, `tawami_tension` and the readers of places, speeds and time.
- `scripts/gates.sh`: every check, on three targets, with the same numbers to the last digit on all of them. CI runs it.
- An [example](docs/examples/chain.cyr): a chain between two hooks.
- The [plan](docs/development/plan.md), the [roadmap](docs/development/roadmap.md) to 1.0.0, eleven [decisions](docs/adr/README.md) and four
  [notes](docs/architecture/README.md) on what the code has to respect.
- `scripts/probes`: the programs that answered the four questions of M0. They are no part of the library.
