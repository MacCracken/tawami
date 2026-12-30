# 019 — Too much is a force

Four mistakes on the way to a strip of steel that stays bent ([ADR 0031](../adr/0031-a-sheet-remembers-its-bends.md)). Each looked like a fault of the law, and none was.

**The strip folded at its clamps.** Its ends were moved by `tawami_move`, once in each frame. That is a frame's way within one small step, and for the points beside the clamp it is a blow: m·x/h², some twenty times what steel yields at. They yielded before anybody could help them. What yields doesn't come back, so what would be a ripple in a cloth is a dent in a sheet. **Whoever moves a sheet leads it** (`tawami_lead`), and begins and ends slowly.

**It folded in the middle.** Once a section flows, a little more moment bends it a lot. So the form is only even as long as each crease gets harder to bend, the further it is bent, if only by a little. The distance l·sin(q/2) did the opposite: the fold with the largest angle had the longest lever. **A measure for a bend has to grow faster than the angle, or as fast**, and never more slowly.

**A strip that was pulled ran away**, by 254 thousandths where 5 were right. The limit was meant to move on with how far it flows, and it did, by what was elastic in it. But when stiff springs give way in a small step, nearly all of what they get longer is the way that their points go in that time, h²/m for each newton. For that strip of copper it was some 450 times 1/k. **What a rule gives way by is both**: 1/k and h²/m. The rule for a crease had that from the start, because it asks where its own force takes it.

**A test said that a twisted square kept 9 % too little.** It turned back while the square was still catching up with its corners, which had gone 4 % further than its middle. A formula for things at rest needs things at rest: settle before you measure, and turn slowly.

What to do about steel. How many small steps a strip wants goes with (t/l²)², t being its thickness and l its link: half as long links want four times as many. So take the longest links that still show the form. `tawami_steps_wanted` counts it. A strip that has too few looks right while it is elastic, because it finds its rest anyway, and is bent in the wrong places once it yields.
