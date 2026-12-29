# 0007 — Two bundles: the solver, and the way to models

**Status**: Accepted
**Date**: 2026-12-28

## Context

A game wants the solver and nothing else. A model wants katachi, and materials from dravya.

## Decision

`dist/tawami.cyr` has the solver and depends only on the standard library. `dist/tawami-model.cyr` has all of that too, and adds the last calculation of
[ADR 0010](0010-the-resting-place.md), the way into a katachi model ([ADR 0016](0016-a-cloth-in-a-model.md)), and later the way from one and dravya's materials. A program takes the one or the other.

## Consequences

- **Positive** — A game doesn't compile a modeler.
- **Negative** — Two bundles to test.
- **Neutral** — Since phase 3.1 the first one also takes `thread` from the standard library ([ADR 0019](0019-a-crew-that-waits-for-tasks.md)), which `cyrius deps` brings along.
- **Neutral** — The last calculation was put here because it was to need hisab. It doesn't ([ADR 0013](0013-a-solver-of-its-own.md)), so it could be in the first bundle as well. That would be the maintainer's decision.

## Alternatives considered

- **One bundle.** Unused code is left out of the program, but it still has to be compiled, and its dependencies have to be there.
