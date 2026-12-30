# 0028 — A solid is a lattice of cubes, not of tetrahedra

**Status**: Accepted
**Date**: 2026-12-29

## Context

The plan has soft solids as a lattice of tetrahedra in any closed shape (M4), as most programs do it. Rubber hardly changes its volume when it is pressed, and simple tetrahedra are known to be too stiff then. How much too stiff, and what helps, was worth knowing before anything was built, because in three dimensions
cubes of half the size mean eight times the points, and twice the small steps.

So the choices were tried with a full system of equations, as an engineer solves it, in a program that has nothing of tawami (`scripts/probes/lattice.py`, P5). How stiff is a bar, as a part of what it should be, when it is only two cubes thick, or four? For rubber (Poisson's ratio 0.4999):

| Lattice | bent, 2 | bent, 4 | twisted, 2 | twisted, 4 |
|---|---|---|---|---|
| six tetrahedra in each cube, each keeps its volume | 87.7 | 66.7 | 2.37 | 1.37 |
| five, the other way round in every second cube, each keeps its volume | 1.48 | 1.12 | 2.07 | 1.41 |
| the same, and the cube as a whole keeps its volume | 1.31 | 1.09 | 2.07 | 1.32 |
| the same, and the cube has 7/10 of the law, the tetrahedra 3/10 | 0.93 | 0.98 | 1.38 | 1.11 |
| both sets of five at once, 7/10 and 3/10 | 0.93 | 0.98 | 1.24 | 1.06 |
| **cubes alone** | **0.99** | **1.00** | **1.02** | **1.00** |

In a flat pad that sticks to two plates, tetrahedra that each keep their volume are 18 to 156 times stiffer than cubes. All the others come within 18 % of these.

## Decision

**A solid is a lattice of cubes, each with eight points.** Cubes, or nearly: a little shorter than asked for, so that whole ones fit the shape along each side.

**A cube follows the law by its mean deformation** (phase 4.2). There are four ways in which it can buckle that this doesn't see: its corners go to and fro by the sign of x·y, y·z, z·x or x·y·z. Each is resisted by itself, with two numbers: 1.6 when the corners move within the plane of the pattern, as in bending, and 0.3 when they move out of it, as in twisting. (The 1.6 is right for rubber. For other stuffs it goes by Poisson's ratio, [ADR 0029](0029-rubbers-law-cube-by-cube.md).) That
this can be done so that bending comes out right is known since Belytschko and Bindeman (1993); the two numbers are ours, from the trial.

**A shape cuts through its cubes, and each counts with what is filled of it.** For that part the volume, the middle and the moments up to the third degree are worked out exactly, but for rounding: the triangles of the surface are cut along the sides of the cubes, and polynomials are summed over the pieces. No place is ever asked whether it is inside, so there is nothing that could be decided
wrongly. The points share the mass by it. (Since 0.4.0 none weighs less than a fiftieth of one within the solid, and the others weigh that much less. The mass and its middle are still those of the shape, its products within 0.6 %: [ADR 0032](0032-a-cube-takes-on-a-form.md).)

**The surface has corners of its own**, each at its place in a cube, at the same part of the way between the eight points wherever these go. It needn't be fine where the shape is flat, nor coarse where the cubes are.

## Consequences

- **Positive** — Two cubes across a bar are enough for 1 to 2 %. The best of the tetrahedra need four for 2 to 6 %, which is about sixteen times the work.
- **Positive** — Fewer rules: a cube has one law and its four patterns, where it had five or ten tetrahedra.
- **Positive** — The mass, its middle and its products x·y, y·z and z·x are those of the shape, whatever the size of the cubes. In 1,500 random lumps what is filled agrees with a formula for pyramids to ten digits.
- **Negative** — When the shape lies askew in the lattice it is less exact. A bar at 45 degrees is off by up to 44 % with two cubes across, 19 % with three and 11 % with four, square or round (`scripts/probes/lattice_cut.py`). So a shape is best laid with its long sides along x, y and z, and then put where it belongs (`tawami_solid_put`). Bars along the lattice that don't fit its cubes are within 4 % when bent, and within 11 % when twisted.
- **Negative** — A surface bends only where it has corners. A long face with corners at its ends stays flat while the solid bends. (What touches is cut finer, [ADR 0030](0030-a-solid-touches-with-its-surface.md). What is drawn is not.)
- **Negative** — Points of a cube that is hardly filled weigh next to nothing. None weighs less than 1e-12 kg, which adds to the mass that much for each of them.
- **Neutral** — A shape has to be closed, and may not go through itself. That is checked as far as the cubes can see it: an overlap that is smaller than a cube may go unnoticed, and is counted twice.

## Alternatives considered

- **Tetrahedra that fit the shape's surface.** It takes a mesher, which is a project of its own, and they would be too stiff all the same.
- **Tetrahedra with points in the middle of their edges**, which aren't too stiff. Each has ten points, and it wasn't tried, as the cubes were good enough.
- **Cubes with the law at eight places.** Too stiff in bending like the tetrahedra, and without end for rubber.
- **Cubes that are only full or empty.** A round bar would have steps, and a mass that depends on where the lattice begins.
