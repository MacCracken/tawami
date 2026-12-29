# 0002 — Cloth, rope and soft solids share one solver

**Status**: Accepted
**Date**: 2026-12-28

## Context

A cloth is a surface, a rope a line, a block of rubber a volume. Games treat them with different programs, and then a rope can't tie a cloth.

## Decision

All of them are points with a mass, held together by rules: a length, a bend, a volume. One solver moves them all, and contact is between points, edges and
faces, whatever they belong to.

## Consequences

- **Positive** — They touch and pull each other without extra work.
- **Positive** — Contact, the hardest part, is written once.
- **Negative** — A rule for one kind must not slow down the others.

## Alternatives considered

- **Two libraries.** The second would copy the solver.
