# 0005 — Materials have measured numbers with a source

**Status**: Accepted
**Date**: 2026-12-28

## Context

Most programs give a cloth knobs from 0 to 1. Nobody can say then whether a result is right.

## Decision

A material is described in SI units: mass for an area, stretch along both threads, shear, bending; for solids, density and the two moduli. Every number has a
source. Solids come from dravya. Fabrics are kept here until dravya takes them (S1 in the plan).

## Consequences

- **Positive** — Results can be compared with a real cloth on a real table.
- **Negative** — Few fabrics at first. Published numbers are rare, and their terms often unclear (P3).
- **Neutral** — A game may still turn the numbers up and down; it then knows what it does.

## Alternatives considered

- **Knobs.** See above.
- **Numbers from other programs' presets.** They are tuned to those programs' solvers, and rarely say where they come from.
