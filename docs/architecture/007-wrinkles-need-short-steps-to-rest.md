# 007 — Wrinkles come to rest only when the small steps are short enough

A cloth that hangs in wrinkles can go on moving for ever while it settles, by some tenths of a millimetre: it lies still for a few seconds, slips, and lies still again. More time doesn't help, nor does
another rate of learning. **More small steps do.**

Measured on 2026-12-28 with a cloth of 0.9 m (150 g/m²) that hangs from two corners 0.66 m apart, `tawami_settle` with the drag of 5; the force that is left, in newtons:

| Points | Small steps in a frame | After 11 to 20 seconds |
|---|---|---|
| 13 × 13, 7.5 cm apart | 3 | goes on moving, 0.3 to 1.7 |
| | 10 | below 1e-6 |
| 33 × 33, 2.8 cm | 20 | goes on moving, 0.001 to 0.02 |
| | 40 | below 1e-7 |
| 45 × 45, 2 cm | 20 | goes on moving, 0.007 to 0.04 |
| | 60 | below 1e-7 |

The likely reason: in a single small step a stiff thread acts much softer than it is. Two points of the 33 × 33 cloth have so little mass that the pass answers with 8 % of the thread's stiffness at 20 steps and with 26 % at 40; the
rest comes later, by learning. A wrinkle that is pressed together may need more than that to hold its shape in the meantime, so it slips, and what was learned is wrong. The method of multipliers, which learning is a
form of, has the same condition: it finds the place only when what acts at once is stiff enough.

**The resting place is there all the same.** `tawami_rest` finds it without small steps, for all of these cloths. Moving on from there, the 45 × 45 cloth slips by 2 mm within a second with 20 small steps in a frame, and
stays within a millionth of a micrometre with 40.

A cloth can rest in more than one way. The 13 × 13 cloth ended at −0.57964 J or at −0.57933 J, depending on the steps and on how its corner was moved.

What follows:
- `tawami_unrest` is to be asked after settling. If it doesn't go down: in a model `tawami_rest`, and in a game `tawami_rate` with twice the small steps, and settle again.
- There is no formula yet for how many it takes, as it depends on the wrinkles.
- A tape, a chain and a gently hanging cloth don't have this trouble.
