# 014 — What flaps has no rest

In a weak wind a rope that hangs comes to rest within seconds. In a strong one it never does, however long it settles, and that is no mistake of the small steps.

Measured on 2026-12-29 with a rope of 1 m, 8 mm and 60 g, `tawami_settle` with 20 small steps in a frame; the force that is left, in millionths of a newton:

| Wind, m/s | After 5 s | 10 s | 30 s | 60 s |
|---|---|---|---|---|
| 6 | 2 | 0 | 0 | 0 |
| 9 | 2 | 0 | 0 | 0 |
| 12 | 14,000 | 2,900 | 420 | 4 |
| 15 | 105,000 | 180,000 | 91,000 | 195,000 |
| 18 | 278,000 | 197,000 | 245,000 | 202,000 |

The reason: a bump in the rope runs along it as a wave, at √(pull/mass of a metre), and the wind presses on it by how it lies. If the part of the wind along the rope is faster than the wave, it pushes the bump on and makes it larger, as it does with waves on water. Near the free end there is hardly any pull, so waves are slow there, and that is where it begins. The drag of
`tawami_settle` holds against that up to about 12 m/s here. A flag does the same.

What follows:
- **`tawami_unrest` after settling says whether there is a rest at all.** If it stays large, take less wind, or let it flap.
- `tawami_rest` still finds the place where all forces cancel, as it doesn't ask whether anything would stay there. In a strong wind that is a picture that no camera ever takes.
- What springs learn while something flaps is wrong ([note 007](007-wrinkles-need-short-steps-to-rest.md)). For a flag that flies: `tawami_frame` from the start, and no `tawami_settle`.
- A knob for flutter isn't needed, but real flags have more to them: the air that goes along with them, and the wake. How often one flaps here is not to be trusted ([ADR 0021](../adr/0021-the-air-meets-plates.md)).
