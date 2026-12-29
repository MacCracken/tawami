# 0007 — Two bundles: the solver, and the way to models

**Status**: Accepted
**Date**: 2026-12-28

## Context

A game wants the solver and nothing else. A model wants katachi, and materials from dravya.

## Decision

`dist/tawami.cyr` has the solver and depends only on the standard library. `dist/tawami-model.cyr` adds the ways from and to katachi, dravya's
materials, and the last calculation of [ADR 0010](0010-the-resting-place.md), which needs hisab.

## Consequences

- **Positive** — A game doesn't compile a modeler.
- **Negative** — Two bundles to test together and apart.

## Alternatives considered

- **One bundle.** Unused code is left out of the program, but it still has to be compiled, and its dependencies have to be there.
