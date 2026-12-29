# 002 — Contact must not add speed

The solver takes a point's speed from how far it moved in a small step. When contact moves a point out of a body, that push would count as speed: 4 cm out of a
seat in a step of 0.8 ms are 48 m/s. With smaller steps it gets worse. The first cloth was shot off its stool that way, and with three times as many steps it
flew higher.

What follows:
- Where a point was is moved along with it, in the direction of the push, so that the push leaves no speed.
- A point is pushed to the nearest side of a body, not to the side it should have come from. That holds for one that is inside to begin with. Since phase 1.4 no other gets inside ([ADR 0014](../adr/0014-contact-is-a-plane.md)).
- "Energy never grows without wind" is a test of its own.
- It has a limit, though: a contact that puts a place right again and again without a force never comes to rest ([note 009](009-what-makes-contact-tremble.md)).
