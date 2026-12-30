# 0033 — A tear goes by energy, and runs between the meshes

**Status**: Accepted
**Date**: 2026-12-29

## Context

Cloth tears where it is pulled hardest, and once it has begun it goes on with a fraction of the force. The obvious rule is a limit for each thread. It is right for a whole cloth. At the end of a tear it isn't, because everything that the tear has cut off pulls there, on one point, and how much that is depends on how fine the meshes are. With such a rule a cloth of half the meshes tears at another force.

Laboratories measure two things: how hard a strip is pulled when it breaks, and how much longer it is then (ISO 13934-1); and with which force a tear goes on, by pulling the two legs of a slit strip apart like trousers (ISO 13937-2).

## Decision

**A cloth that can tear is a set of meshes** (`tawami_tears`, `src/tear.cyr`), each of which knows its four corners. When threads part, a point becomes two, and each of its meshes goes with one of them. The thread between two meshes that no longer share both ends becomes two of half the width. So nothing goes lost, and a tear runs along the lines of points, as it runs along threads.

**A whole cloth parts by strength**: where the threads at a point are pulled as hard as a strip breaks at. Before that they become stiff. How stiff a fabric is, is measured at the small loads of use, and by that number it would be some four times as long when it breaks. So from half its elongation on, a thread follows the straight line to where it breaks.

**A tear goes on by energy**: when the cloth would give away, for each metre by which the tear gets longer, what a metre of tearing takes. That is twice the force of the trouser test (Rivlin and Thomas 1953). What it would give away is a sum over the four meshes around the end of the tear, each with its forces and how it lies (Rice 1968; Eshelby's force on a point of the material). It counts forces that cancel each other exactly as nothing. What is left of the forces at a point that is being thrown about moves it, and is taken off first.

**A tie takes up that energy.** The two halves of a point hold on to each other when they part. They begin with the force that was there, and let go when they are as far apart as the two behind them were. In between the tie does just the work that this piece of the tear takes. Only then can the next point go.

**To the side** a tear would give away a quarter of what it does straight on, and half of what pulls it that way (from the first terms of Cotterell and Rice 1980, for a turn by a right angle in a stuff that is alike in all directions). So it turns when the threads ahead take more than four times as much as those beside it.

## Consequences

- **Positive** — In the trouser test the pull rises to 1.08 times the force that was asked for, and is 0.84 of it in the mean while it tears, in both directions of the cloth (`tests/rip.tcyr`).
- **Positive** — A flat sheet with a slit tears where the energy says. That comes from another program, with a full system of equations (`scripts/probes/slit.py`). Three nets of 24 × 24 meshes were within 3 % of it, and the two of 16 × 16 in the tests are 5 % above it and 0.2 % below.
- **Positive** — A strip breaks at 2,982 N/m where 3,000 were asked for, and 15.3 % longer where it should be 15.
- **Positive** — Nothing passes through anything, torn edges included. In 48 random worlds no energy is won, motion stays, and threads and kernels change no bit (`tests/tear.fcyr`). `tawami_rest`, sleep, wind and the way into a katachi model all know torn cloths.
- **Negative** — A tear pulls hard on points that weigh next to nothing. With 20 small steps in a frame a light cloth is far too long around the end of a tear, and tears up to a tenth too early, or jerks. `tawami_steps_wanted` counts it, once something pulls.
- **Negative** — It goes on by one mesh in a small step at most: with meshes of 2 cm and 1,200 small steps a second that is 24 m/s.
- **Negative** — 1,024 points that could tear take 0.4 ms more for a frame. While they do, a frame takes 2.4 ms in the mean, and 4.4 at most.
- **Negative** — A cloth has more points after it has torn, so a program has to ask which ones a mesh has (`tawami_mesh`) when `tawami_torn` has changed.
- **Neutral** — Sheets of metal and paper (`tawami_sheet`) don't tear yet, and a point that is held never parts: its neighbours do.
- **Neutral** — The nine fabrics have no numbers for this, as their paper has none. One paper with both numbers for cotton was found, but its text and its table disagree.

## Alternatives considered

- **A limit for each spring, and springs that vanish**, as games do. The meshes beside them vanish as well, or hang on by their diagonals, and the force depends on the mesh.
- **Ties with one constant force along the whole tear** (Dugdale 1960). It needs no sum around the end, and gives the trouser test exactly. But a flat sheet was up to 50 % too strong in meshes of 1 cm, and in a finer model of it the ties held edges together that were six meshes apart. In a game that looks like glue.
- **Ties whose force falls evenly to nothing.** Better for the flat sheet, but the trouser test then swings by half.
- **To take away the torn meshes.** Simple, but the cloth loses a strip as wide as a mesh with every tear.
