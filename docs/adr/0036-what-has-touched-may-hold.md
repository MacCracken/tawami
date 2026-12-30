# 0036 — What has touched may hold

**Status**: Accepted
**Date**: 2026-12-30

## Context

Wet sand stands as a wall, and snow lies loosely until somebody steps on it. Both are grains that hold on to each other. Two ways were there: a law for a stuff that is one piece, with its own numbers for pressing and tearing, or the grains of [ADR 0035](0035-grains-are-points-of-this-library.md) and contacts that pull.

## Decision

**A contact between grains that have touched may pull**, up to a force. As long as that is enough the two stay as far apart as they are. When it isn't, or when they are further apart than a twentieth, they let go, and only touching joins them again. Rubbing counts the pull in: rub · (push + pull). That is all.

**Whoever makes sand says how hard one has to pull until it parts**, in Pa (`sticks`), and not what a contact holds. A contact holds that strength on a square as wide as a grain, times a number that depends on the slope and was measured with 50 blocks that were pulled apart ([note 025](../architecture/025-how-grains-hold-together.md)). So it stays right for grains of any size.

**Snow is nothing of its own.** Light grains that stick are snow.

**Of two sands that touch the one that sticks less decides.** Grains don't stick to bodies, cloth or solids.

## Consequences

- **Positive** — A block parts at the strength it was given, within 8 %. A wall of wet sand stands as high as Mohr and Coulomb say, and a taller one falls.
- **Positive** — Snow came for nothing. Grains stay where they first touch, and fill a quarter of their space. Pressed they fill half of it, and stay so.
- **Positive** — Sand that doesn't stick is what it was, to the last bit.
- **Negative** — Strong, fine sand wants many small steps: 1 kPa 20 for grains of 8 mm, and 90 for 2 mm. With fewer it is too weak. `tawami_steps_wanted` counts it in.
- **Negative** — A snowball doesn't stick to a wall, and nothing melts, dries or freezes together with time.
- **Neutral** — 32 bytes more for each four contacts.

## Alternatives considered

- **Snow as one stuff**, with a law for how it is pressed and torn, on a grid or in cubes (`tawami_solid_yields` and `tawami_solid_tears` together come near to it). For a wall or a snowman that is one piece cubes are better. What is poured, trodden and thrown needs grains.
- **A pull that reaches out**, as water between two grains does, which draws them together. Grains that weren't touching would jump at each other, and a heap would shrink. Holding is enough.
- **The number for a contact by Rumpf's formula alone.** It takes all contacts in a section to part at once. They part one after the other, at 0.35 of that.
