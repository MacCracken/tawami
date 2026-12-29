# tawami — Current State

> Refreshed every release. CLAUDE.md is preferences/process/procedures
> (durable); this file is **state** (volatile).

**Last updated**: 2026-12-28

## Version

`VERSION` says **0.1.0**, which is not released. It comes after M2 ([roadmap](roadmap.md)).

## Where it stands

- **M0 is done**: the repository, the decisions, and the probes' answers.
- **The library is empty.** Next is phase 1.1: points, rules, small steps.
- **Open, for the maintainer**: D12 of the [plan](plan.md#2-decisions) (the resting place, exactly), and where the numbers of fabrics come from (P3), which
  can wait until 0.2.0.

## Toolchain

- **Cyrius pin**: `6.7.24` (in `cyrius.cyml [package].cyrius`)

## Tests

The scaffold's own only: one suite, a benchmark stub and a fuzz stub.

## Dependencies

- stdlib — see `cyrius.cyml`
- From 1.5: katachi 0.1.0 with hisab 3.6.0, for the second bundle only. From 0.3.0: dravya 2.2.0

## Users

None yet. katachi is to be the first ([ADR 0008](../adr/0008-the-stool-first.md)).
