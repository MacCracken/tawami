# 0009 — Sand and snow stay in pravash

**Status**: Accepted
**Date**: 2026-12-28

## Context

pravash has the material point method, with sand in 2D. The maintainer said on 2026-12-28 that work on pravash may be part of this plan.

## Decision

3D, snow and threads for that method are planned here (§5 of the [plan](../development/plan.md)) and built there, by pravash's rules and as its release. This
library only meets the grains: it hands over places, speeds and forces as plain arrays.

## Consequences

- **Positive** — One solver for grains in AGNOS, and pravash's other users get it too.
- **Positive** — Neither library needs the other to be built.
- **Negative** — M6 depends on another project's release.
- **Neutral** — A US patent on this method for grains (US 10019827) turned up in a search. Nobody has read it. It comes before V3.

## Alternatives considered

- **A solver for grains here.** It would be the second.
