# 006 — Too few small steps make a bend swing slowly

One pass treats bending as softer than it is, and the more so, the closer the points are. Nothing shakes and nothing flies apart: the cloth looks heavier and lazier than it is.

A clamped strip of 4 cm (150 g/m², B = 5e-6 N·m) swings without gravity or drag. How long a swing takes, over the formula of a clamped beam:

| Links | Small steps in a frame | h²·B/(ρ·l⁴) | Time over the formula |
|---|---|---|---|
| 5 | 20 | 0.0057 | 1.039 |
| 5 | 80 | 0.0004 | 1.034 |
| 10 | 20 | 0.090 | 1.115 |
| 10 | 80 | 0.0057 | 1.014 |
| 20 | 20 | 1.45 | 2.22 |
| 20 | 80 | 0.090 | 1.118 |
| 20 | 320 | 0.0057 | 1.010 |

With enough steps what is left comes from the few points, about 0.9/n². The rest is about h²·B/(ρ·l⁴), as long as that is well below 1. h is the small step, l the distance of the points, ρ the mass of a square metre.

What follows:
- Half the distance needs four times the small steps, and for a cloth that is 16 times the work.
- `tawami_steps_wanted(w, part)` turns the formula round. Asked for 1 %, it gave swings that were too slow by 0.7 to 1.1 %; asked for 5 %, by 3.3 to 5.2 % (`tests/enough.tcyr`).
- At rest none of this counts ([ADR 0011](../adr/0011-springs-learn.md)).
- Lengths have a measure of their own, `tawami_too_long`: how much too long the worst spring was after the last small step.
