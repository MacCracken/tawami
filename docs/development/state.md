# tawami — Current State

> Refreshed every release. CLAUDE.md is preferences/process/procedures
> (durable); this file is **state** (volatile).

**Last updated**: 2026-12-28

## Version

`VERSION` says **0.1.0**, which is not released. It comes after M2 ([roadmap](roadmap.md)).

## Where it stands

- **M0 is done**: the repository, the decisions, and the probes' answers.
- **Phase 1.1 is done**: points, springs, ropes, small steps, and settling. A hanging tape, chains and nets rest within 1e-10 m of where they should.
- **Phase 1.2 is done**: bending, twist, and cloths with the numbers of a fabric. A beam sinks as its formula says, with a mistake of 1/n² for n links. No contact yet:
  a cloth falls through everything, itself included.
- **Known limits**: very stiff or fine bending settles slowly, and a cloth with wrinkles may need more small steps to come to rest at all
  ([note 007](../architecture/007-wrinkles-need-short-steps-to-rest.md)). `tawami_unrest` shows both.
- **Next is phase 1.3**, the last calculation that finds the resting place.
- **pravash's first part is done ahead of time**: sand and solids in 3D (V1 and V2, phase 6.1), released as its 2.2.0 on 2026-12-28.
- **Open, for the maintainer**: whether grains for games become points of this library
  (the [plan](plan.md#51-sand-for-games), §5.1); and where the numbers of fabrics come from (P3), which can wait until 0.2.0.

## Toolchain

- **Cyrius pin**: `6.7.24` (in `cyrius.cyml [package].cyrius`)

## Tests

- 7 suites with 226 checks, on x86_64, aarch64 (qemu) and Windows (wine), and with checked array bounds. What they measure, 117 numbers, is the same on all of them to
  the last digit
- the second calculation, `tests/newton.cyr`: Newton's method with a full system of equations, which shares no code with the library
- a fuzzer: 600 random worlds with ropes, bends and cloths, each moved twice, and 3,000 calls with odd numbers, under poisoned memory
- two examples with the output they must print
- `bash scripts/gates.sh` runs all of it in under a minute

## Speed

`cyrius bench tests`, a frame of 20 small steps on one core of a Ryzen 7 5800H, which was nearly idle: a cloth of 32 × 32 points 8.8 ms, the same once it has learned 17.5 ms, a rope of
1,000 links 1.3 ms. That cloth has 3,906 springs, 1,920 bends and 961 twists. In phase 1.1, with other work on the machine, its springs alone took 5.3 and 8.8 ms.

## Dependencies

- stdlib — see `cyrius.cyml`
- For the second bundle only: hisab 3.6.0 from 1.3, and katachi 0.1.0 from 1.6. From 0.3.0: dravya 2.2.0

## Users

None yet. katachi is to be the first ([ADR 0008](../adr/0008-the-stool-first.md)).
