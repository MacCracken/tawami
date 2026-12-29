# 011 — A known force can build up

What a spring has learned ([ADR 0011](../adr/0011-springs-learn.md)) is there from the start of a small step, along the line that the spring has at that moment. That is a step by where things were, not by where they will be, and such steps have a limit.

A chain of points of mass m, a distance l apart, under a pull T, swings fastest when every second point goes the other way: (2·π·f)² = 4·T/(m·l). Such steps of h seconds are stable as long as h·2·π·f is below 2. That is

**T·h²/(m·l) < 1**

Measured on 2026-12-28, a string of 40 cm and 0.4 g between two hooks, 60 frames a second, after `tawami_rest`:

| Links | Small steps | T·h²/(m·l) | Moves in half a second |
|---|---|---|---|
| 160 | 40 | 2.40 | 14 mm |
| 160 | 60 | 1.07 | 0.3 mm |
| 160 | 70 | 0.78 | nothing |
| 80 | 30 | 1.07 | 0.7 mm |
| 80 | 40 | 0.60 | nothing |

Without any knowledge nothing builds up, but the string hangs too low instead (note 001).

What follows:
- `tawami_steps_wanted` asks for a half of the limit, once springs have learned something. `tests/enough.tcyr` tries both sides of it.
- It concerns what is light, fine and tight: threads, strings, hair. In the stool's cloth the number is about a thousandth.
- **Strips that are stiff against bending are worse.** Their limit lies lower, and what is beyond it grows slowly: with 160 links of 2.5 mm and 0.001 N·m², a held strip swings away with 160 small steps in a frame and creeps with 320. `tawami_steps_wanted` asks for thousands there, for another reason
  ([note 006](006-too-few-steps-slow-a-bend.md)), and is right.
- Limiting what a spring may know doesn't help. Then nothing builds up, but the strip falls.
