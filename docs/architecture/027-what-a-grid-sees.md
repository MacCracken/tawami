# 027 — What a grid sees, and what it can't

Hair feels hair by a grid ([ADR 0039](../adr/0039-hair-among-hair-by-a-grid.md)). Four things about it aren't obvious.

**A law for a whole can become one for a place.** Goldstein and others give the pressure in a ponytail by its radius R: Π = 0.85 · (1 − R/6 cm), with P = Π·λ·g·ρ·R/4, where λ is the mass of a metre of hair and ρ how many hairs go through a square metre. For their 9,500 hairs R is √(9,500/(π·ρ)). Put in, everything goes by ρ alone: P = P0 · (√(ρ/ρ\*) − 1), with P0 = 0.683 Pa and ρ\* = 9,500/(π·(6 cm)²). They say themselves that the energy behind it is one of the place. The energy of a metre of hair follows from P = ρ²·du/dρ: u = P0/ρ\* · (1 − √(ρ\*/ρ)). It has an end, 8.1e-7 J, however crowded it is. So nothing ever flies apart.

**A force must not jump.** With even parts in a cell its slope is a step function of the place. A point that would come to rest near such a step is thrown to and fro by a frame's worth of it, 2.5 m/s² for 1/60 s, which is just the 20 mm/s that it trembled with. With quadratic splines the slope is continuous, and it comes to rest.

**A brake has to know the speed of now.** The grid is worked out once a frame. A push may be that old. A brake may not: a strand that swings back within a frame is then pushed on its way. So the grid only says how fast the others are, and the small step brakes against that.

**What is thinner than a cell is a matter for a formula.** Hair that lies down is some millimetres thick, and a cell has 2.5 cm. The same pressure under the weight of what lies above gives the height y at which a part u of the layer is below, where s = √(ρ\*/ρ) falls evenly from the top with 1.275 cm to go to 0: y = 1.275 cm · (1/(1 + L·(1 − u)) − 1/(1 + L)). With one u for each strand, evenly spread, the layer is right without anybody pushing. How much hair lies there the grid knows well enough: a sheet finds 11/20 of its hair at its own place on the average, wherever it lies between two corners.
