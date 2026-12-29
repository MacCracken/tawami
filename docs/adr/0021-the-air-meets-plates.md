# 0021 — The air meets each face as a flat plate, and each free thread as a cylinder

**Status**: Accepted
**Date**: 2026-12-29

## Context

Phase 3.3 is wind through pavan's fields. pavan knows how fast the wind is at each height and how dense the air, and what it does to wings. Nobody had what it does to a cloth. A cloth is light: without air a sheet of 100 g/m² falls ever faster, in air it never gets beyond 1.2 m/s.
To work out how the air flows around a cloth would take more than all the rest of the library. Films and games take a law for each triangle, by the angle at which the wind meets it. Often its numbers are knobs (Wilson and others, *Simulating Wind Effects on Cloth and Hair in Disney's Frozen*, SIGGRAPH 2014, have one for lift and one for drag).

## Decision

**Each face is a flat plate, with the pressure that was measured on plates**: C(a) = plate · sin a/(0.56 + 0.44 · sin a), at right angles to it, a being the angle between the plate and the stream. That is Hoerner's law, as Lindenburg quotes it with the pressure behind the plate (ECN-C--03-025, 2003, §2.3.1). At a small angle it grows with the angle, and there it is lift.
`plate` is what holds at 90 degrees: about 1.2 for a plate up to five times as long as it is wide, 2.0 for a long strip (the same, §2.2). Ortiz, Rival and Wood (*Energies* 8, 2015) measured 1.07 on a square.

**Each thread that is no side of a face is a long cylinder** and feels only the stream across it (Relf and Powell 1917; Divaret and others 2014, who measured 1.1). **Along both the air rubs**, by a number that pavan has (`pavan_skin_friction_laminar`, `pavan_skin_friction_turbulent`).

**The stream is the wind less how fast the place itself moves.** So still air slows what falls, and it never gives energy.

**In a cloth the air is shared out as the mass is.** With a third of a triangle for each corner, every second point of a cloth got twice as much as its neighbours, as the diagonals go by turns.

**tawami takes numbers, and pavan gives them.** The wind, or the wind at up to 256 heights, and the density. Neither library needs the other ([ADR 0009](0009-grains-stay-in-pravash.md) has the same for pravash). The [guide](../guides/wind.md) has the few lines in between, and a suite and an example use both.

**`tawami_rest` in a wind** holds the pressure as it is while it looks for the resting place, and then asks the air anew. In a wind that is stronger than the weight it would go too far each time, so the next pressure to try comes from the last six answers (Anderson 1965).

## Consequences

- **Positive** — The formulas hold: a plate and a cylinder at 40 angles to 1e-10 N, a sheet falls by V·tanh(g·t/V) and ends at V to ten digits, and a rope in a wind by heights hangs where a calculation of the suite's own puts it, within 1e-12 m after settling and 1e-13 m by `tawami_rest`.
- **Positive** — A flag hangs in a breeze and flaps in a wind, without a knob for that ([note 014](../architecture/014-what-flaps-has-no-rest.md)).
- **Positive** — Only + − × ÷ and √, so the bits are the same everywhere, and no step is too long for it: the stream is stopped at most, never turned round.
- **Negative** — No part shelters another, and none is in another's wake. Behind a sail there is as much wind as before it.
- **Negative** — The air has no mass. What flaps sets air in motion, of the order of its density times the length of the waves, and for a thin flag that is as much as it weighs itself. So real light flags flap more slowly.
- **Negative** — The law was measured on stiff plates of finite size in a steady stream, and it is used for each small triangle of a cloth that moves. How right that makes a flag as a whole hasn't been compared with a measured one.

## Alternatives considered

- **Only the part of the wind that meets the face squarely counts**, as for the cylinder. At small angles that gives far too little: a sixteenth at 6 degrees.
- **A knob for lift and one for drag.** Nobody can measure them.
- **pravash's solver for the air around the cloth.** Minutes for a second. Perhaps for a model, when somebody asks.
- **A bundle of its own for pavan's types**, as pavan has for impetus. It would be five lines.
