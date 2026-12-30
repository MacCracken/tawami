# 025 — How grains hold together

Measured on 2026-12-30.

**What a contact must hold for a strength.** 576 grains were packed in a pail, taken out, held at both ends and pulled apart without gravity. If all contacts in a section parted at once, each would have to hold 0.67 of the strength on a square as wide as a grain, with 0.6 of the space full (Rumpf 1970). With just that a block carried

| `slope` | 0 | 0.3 | 0.6 | 0.9 | 1.2 |
|---|---|---|---|---|---|
| of what was given | 0.14 | 0.23 | 0.35 | 0.39 | 0.40 |

in the mean of six blocks each. A contact that has parted loads its neighbours, and without rubbing they slide out of the way. It was the same share for 300 and for 5,000 Pa, for grains of 4 and 10 mm, and for slow and fast pulling. The curve in `_tawami_grain_bond` makes up for it. 30 other blocks then carried 0.92 to 0.99 of what they were given. Small ones, six grains wide, carry 0.8 to 0.95.

**It takes small steps.** The force of a contact moves a grain by force · h² / mass in a small step. When that is more than the twentieth up to which it holds, it is torn before its neighbours have taken over their part. With 20 small steps 10 kPa came out as 3.2 kPa for grains of 8 mm, and with 60 as 8.7. `tawami_steps_wanted` said 69.

**A wall.** Blocks of 8.7 cm on a floor, with a slope of 0.65:

| Strength, Pa | 0 | 50 | 100 | 200 | 300 | 400 |
|---|---|---|---|---|---|---|
| Height after three seconds, cm | 3.6 | 4.0 | 4.6 | 5.6 | 8.7 | 8.7 |

By Mohr and Coulomb it takes 190 Pa, 2 · strength / weight · tan²(45° + φ/2), and about 280 when a crack opens at the top first, which is what sand does.

**Snow.** Grains of 8 mm, as heavy as ice, fall gently into a pail, are pressed by thirty times their weight, and are let go again. How much of the space they fill:

| Strength, Pa | Fresh | Pressed | Afterwards |
|---|---|---|---|
| 0 | 0.60 | 0.63 | 0.59 |
| 100 | 0.47 | 0.60 | 0.55 |
| 1,000 | 0.24 | 0.56 | 0.53 |
| 3,000 | 0.19 | 0.50 | 0.50 |

Each grain stays where it first touches, so they build bridges and towers, 170 to 220 kg in a cubic metre. Weight breaks these, and what comes to touch then holds again. Nothing in the program knows of snow.
