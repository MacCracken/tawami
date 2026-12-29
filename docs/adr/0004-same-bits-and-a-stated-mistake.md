# 0004 — The same bits everywhere, and a stated mistake

**Status**: Accepted
**Date**: 2026-12-28

## Context

The rule of the sibling libraries, 1 ulp of the exact result, can't hold here. A cloth in motion has no exact result that could be written down, and every
solver stops somewhere.

## Decision

Two promises in its place. **The same input gives the same bits** on every target and with every number of threads. **For each quality the largest mistake is
stated**, measured against exact answers and against a second calculation, together with how far apart the points were. More steps are always allowed.

## Consequences

- **Positive** — Files and recorded games can be compared byte by byte.
- **Positive** — "How many steps" is a choice between time and a known mistake.
- **Negative** — A statement holds for what was measured. A new kind of cloth needs its own measurement.
- **Negative** — No shortcut that depends on time, on threads or on the order of memory.

## Alternatives considered

- **1 ulp.** No solver reaches it.
- **"It looks right."** Can't be tested, and the trial shows why: a fine cloth with few steps looks smooth and is centimetres off.
