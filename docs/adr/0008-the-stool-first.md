# 0008 — A cloth on katachi's stool is the first use

**Status**: Accepted
**Date**: 2026-12-28

## Context

A library without a user drifts. kiran's port comes first, and no game of ours has cloth yet.

## Decision

The first use is a model: katachi's stool gets a cloth, and hada's linen when that exists (its phase 6.3). It is computed once, when the model is built.

## Consequences

- **Positive** — Speed doesn't matter, so the first release can be about being right.
- **Positive** — `katachi-view` shows the result, and katachi's gate keeps its bytes.
- **Negative** — Whatever only games need, such as wind and pushing back, is tried late (M7).

## Alternatives considered

- **kiran.** Not before its port.
- **cyrius-mine-cart's whip.** The game computes in whole numbers, and its step 8 is not begun.
- **Super Plumber Twins.** A scaffold.
