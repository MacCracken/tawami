# 0003 — Many small steps, each solved once

**Status**: Accepted
**Date**: 2026-12-28

## Context

Cloth is stiff along its threads and soft across them. A simple method flies apart unless its steps are tiny; a careful one solves a large system of equations
in each step.

## Decision

Extended position-based dynamics (Macklin, Müller and Chentanez, 2016) with many small steps and one pass in each (Macklin and others, 2019). Stiffness is given
in real units.

## Consequences

- **Positive** — It stays stable whatever happens, and is short: 90 lines in the trial.
- **Positive** — The inner loop needs only + − × ÷ and √ ([note 003](../architecture/003-same-bits-for-free.md)).
- **Negative** — The mistake grows quickly with finer points ([note 001](../architecture/001-finer-needs-more-steps.md)).
- **Neutral** — Whether a resting cloth is finished by a second method is open: D12 in the [plan](../development/plan.md#2-decisions).

## Alternatives considered

- **Large steps with equations** (Baraff and Witkin, 1998). Fewer steps, each far dearer, and harder with contact. It is the second calculation in the tests.
- **Points and springs, stepped forward.** Stiff cloth would need thousands of steps in a frame.
