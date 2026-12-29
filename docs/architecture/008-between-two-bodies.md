# 008 — Between two bodies

A wedge between two bodies is where simple contact fails. Each side pushes a point into the other, and with one look at each body the point falls right through: measured with two smooth slopes and a point that is shot in at 30 m/s, it was
2 cm deep in a side when they were 40 degrees apart, sank a metre at 11 degrees, and fell right through at 2. It isn't a rare case. Where a ball lies on a floor, the gap around the place where they touch is such a wedge, down to an angle of 0.

A second trap: the two sides disturb each other's rubbing even when nobody pushes anybody into anything. In a groove of 90 degrees, one look at each side let a point slide 0.12 % too far.

What follows, and is done since phase 1.4 ([ADR 0014](../adr/0014-contact-is-a-plane.md)):
- A point that touches two bodies is worked on in turns until nothing changes.
- Turns get slow in a narrow wedge. After 40 of them the point is stopped before it crosses a plane, which is always possible, as it began outside.
- When that happens, the forces are not known. In a smooth wedge of a few degrees `tawami_pressure` says too little: right at 11 degrees, but half of the truth at 2.3. The place is right, and so is `tawami_unrest`, which works out by itself what bodies can hold.
