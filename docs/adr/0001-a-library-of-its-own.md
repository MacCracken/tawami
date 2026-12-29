# 0001 — A library of its own, called tawami

**Status**: Accepted
**Date**: 2026-12-28

## Context

impetus moves rigid things and leaves cloth, rope and soft bodies to "a separate library", which didn't exist. pravash moves what flows. dravya computes how
materials answer to a load, and has no time in it.

## Decision

A repository of its own. The name is **tawami** (撓み, Japanese: how far something gives way under a load). The license is GPL-3.0-only, the toolchain cyrius
6.7.24, with hisab 3.6.0, dravya 2.2.0, pravash 2.1.0 and impetus 2.1.0 as the neighbours' versions.

## Consequences

- **Positive** — A model can have a cloth without a physics engine, and a game without a modeler.
- **Negative** — One more repository to keep in step.
- **Neutral** — Nothing of that name in the AUR, on PyPI, npm or crates.io (2026-12-28).

## Alternatives considered

- **In impetus.** Its scope excludes it, and its solver is made for few bodies with many shapes.
- **In pravash.** Things that flow have no shape to go back to and need another method.
- **In dravya.** It would need time, contact and shapes.
- **Other names.** shinari (撓り, the springy bend), hizumi (歪み, strain, but also distortion), nuno (布, cloth: only half of it, and taken on npm).
