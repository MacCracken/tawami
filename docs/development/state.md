# tawami — Current State

> Refreshed every release. CLAUDE.md is preferences/process/procedures
> (durable); this file is **state** (volatile).

**Last updated**: 2026-12-28

## Version

`VERSION` says **0.1.0**, which is not released. It comes after M2 ([roadmap](roadmap.md)).

## Where it stands

- **M0 is done**: the repository, the decisions, and the probes' answers.
- **Phase 1.1 is done**: points, springs, ropes, small steps, and settling. A hanging tape, chains and nets rest within 1e-10 m of where they should.
- **Phase 1.2 is done**: bending, twist, and cloths with the numbers of a fabric. A beam sinks as its formula says, with a mistake of 1/n² for n links.
- **Phase 1.3 is done**: `tawami_rest`, the last calculation, in the second bundle. It takes a world that has settled a little to its exact resting place: 1e-13 N is left on a cloth, also on
  one in wrinkles that never rests by small steps.
- **Phase 1.4 is done**: floor, ball, capsule, disc and box, which stand still. A point that is outside stays outside, at any speed; rubbing follows Coulomb's law; what lies on something rests exactly.
- **Phase 1.5 is done**: threads and faces touch bodies as well, so the edge of a seat doesn't show between the points. A cloth still goes through itself.
- **Known limits**: with too few small steps a cloth in wrinkles doesn't come to rest, and doesn't stay where `tawami_rest` has put it ([note 007](../architecture/007-wrinkles-need-short-steps-to-rest.md)).
  In loose heaps with a billion times stiffer springs beside soft ones, `tawami_rest` may run out of turns; it says how much force is left.
  `tawami_rest` leaves a world with bodies as it is (phase 2.2). What moves more than 3 cm in a small step may dip into a body for a moment. A cloth on a body may go on trembling by a tenth of a millimetre or two with 40 small steps in a frame or fewer: 5 of 23 did, and with 80 none of 22 ([note 009](../architecture/009-what-makes-contact-tremble.md)). In a smooth wedge of a few degrees `tawami_pressure` says too little ([note 008](../architecture/008-between-two-bodies.md)).
- **Next is phase 1.6**, into a model: a part of katachi, places in the texture, and a second layer for thickness.
- **pravash's first part is done ahead of time**: sand and solids in 3D (V1 and V2, phase 6.1), released as its 2.2.0 on 2026-12-28.
- **Open, for the maintainer**: whether grains for games become points of this library
  (the [plan](plan.md#51-sand-for-games), §5.1); where the numbers of fabrics come from (P3), which can wait until 0.2.0; and whether `tawami_rest` should be in the first bundle too, as it needs
  no other library ([ADR 0007](../adr/0007-two-bundles.md)).

## Toolchain

- **Cyrius pin**: `6.7.24` (in `cyrius.cyml [package].cyrius`)

## Tests

- 11 suites with 422 checks, on x86_64, aarch64 (qemu) and Windows (wine), and with checked array bounds. What they measure, 285 numbers, is the same on all of them to
  the last digit
- the second calculation, `tests/newton.cyr`: Newton's method with a full system of equations, which shares no code with the library
- three fuzzers under poisoned memory: 600 random worlds with ropes, bends and cloths, each moved twice, and 3,000 calls with odd numbers; 600 with bodies; and 400 random worlds brought to rest, each twice.
  40 of these are not reached; more than 60 would be an error
- four examples with the output they must print
- `bash scripts/gates.sh` runs all of it in about a minute

## Speed

`cyrius bench tests`, a frame of 20 small steps on one core of a Ryzen 7 5800H, which was nearly idle: a cloth of 32 × 32 points 8.8 ms, the same once it has learned 17.5 ms, a rope of
1,000 links 1.3 ms. That cloth has 3,906 springs, 1,920 bends and 961 twists. In phase 1.1, with other work on the machine, its springs alone took 5.3 and 8.8 ms. A cloth
of 31 × 31 points that has learned takes 17 ms in the air, and 25 to 29 ms on a round table or a ball.

`tawami_rest` for a cloth of 32 × 32 points in wrinkles that has settled for 4 seconds: 0.46 s. One of 61 × 61 that had settled for 2 seconds took about 20 s.

## Dependencies

- stdlib — see `cyrius.cyml`
- For the second bundle only: katachi 0.1.0 from 1.6, and hisab 3.6.0 with it. From 0.3.0: dravya 2.2.0

## Users

None yet. katachi is to be the first ([ADR 0008](../adr/0008-the-stool-first.md)).
