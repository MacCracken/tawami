# tawami — Current State

> Refreshed every release. CLAUDE.md is preferences/process/procedures
> (durable); this file is **state** (volatile).

**Last updated**: 2026-12-28

## Version

`VERSION` says **0.1.0**, which is not released. It comes after M2 ([roadmap](roadmap.md)).

## Where it stands

- **M0 is done**: the repository, the decisions, and the probes' answers.
- **Phase 1.1 is done**: points, springs, ropes, small steps, and settling. A hanging tape, chains and nets rest within 1e-10 m of where they should. No bending, no
  contact and no cloth yet.
- **Next is phase 1.2**, bending.
- **pravash's first part is done ahead of time**: sand and solids in 3D (V1 and V2, phase 6.1), released as its 2.2.0 on 2026-12-28.
- **Open, for the maintainer**: whether phase 1.3 is still needed ([ADR 0011](../adr/0011-springs-learn.md)); whether grains for games become points of this library
  (the [plan](plan.md#51-sand-for-games), §5.1); and where the numbers of fabrics come from (P3), which can wait until 0.2.0.

## Toolchain

- **Cyrius pin**: `6.7.24` (in `cyrius.cyml [package].cyrius`)

## Tests

- 4 suites with 140 checks, on x86_64, aarch64 (qemu) and Windows (wine), and with checked array bounds. What they measure, 56 numbers, is the same on all of them to
  the last digit
- the second calculation, `tests/newton.cyr`: Newton's method with a full system of equations, which shares no code with the library
- a fuzzer: 600 random worlds, each moved twice, and 3,000 calls with odd numbers, under poisoned memory
- an example with the output it must print
- `bash scripts/gates.sh` runs all of it in under a minute

## Speed

`cyrius bench tests`, a frame of 20 small steps on one core of a Ryzen 7 5800H that had other work: a net of 32 × 32 knots with 3,906 springs 5.3 ms, the same once its
springs have learned 8.8 ms, a rope of 1,000 links 1.7 ms. That is 67 and 112 ns for a spring in a small step.

## Dependencies

- stdlib — see `cyrius.cyml`
- For the second bundle only: hisab 3.6.0 from 1.3, and katachi 0.1.0 from 1.6. From 0.3.0: dravya 2.2.0

## Users

None yet. katachi is to be the first ([ADR 0008](../adr/0008-the-stool-first.md)).
