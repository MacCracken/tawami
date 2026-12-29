# 0025 — Nine fabrics from one paper, each number from the instrument that measures what it means

**Status**: Accepted
**Date**: 2026-12-29

## Context

Fabrics need measured numbers with a source ([ADR 0005](0005-measured-numbers.md)). Published ones are rare, and their terms often unclear (P3 in the [plan](../development/plan.md)). The maintainer chose the nine woven fabrics of Petrak, Mahnić Naglić, Rogale and Geršak,
*Analysis of Polygonal Computer Model Parameters and Influence on Fabric Drape Simulation*, [Materials 14(21), 2021, 6259](https://doi.org/10.3390/ma14216259), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The paper measured each fabric with two systems. They don't agree:

| | FAST | KES-F |
|---|---|---|
| Stretch | at 98 N/m | at 490 N/m, where the fabrics are 1.9 to 2.9 times as stiff |
| Shear | 16 to 67 N/m | 1.0 to 1.7 times as much |
| Bending | a strip hangs over an edge | 0.23 to 0.45 times as much: a piece is bent evenly to and fro, and the slope of the moment is taken |

The first plan was to take all of FAST, because it comes in SI units and at small loads.

## Decision

**Each number comes from the instrument whose way of measuring is what the library means by it.**

- **Bending from KES-F.** `bend_along` is by how much the moment grows with the curvature, and that is what it measures. In a strip that hangs, the rubbing between the threads helps to hold it up, and FAST counts that as stiffness.
- **Stretch and shear from FAST.** Cloth that lies or hangs carries a few newtons for each metre at most, and 98 is nearer to that than 490.

**Two numbers are taken as misprints**: the bending across of the polyesters of 160 and 178 g/m². The paper has 0.3980 and 0.4440 cN·cm, ten times what the other seven fabrics lead one to expect from FAST. The paper also says how well this column goes with the measured drape, r = 0.916. As printed it comes out as 0.30, and with 0.0398 and 0.0444 as 0.91.

**A fabric is named after what it is made of and what it weighs**: `TAWAMI_WOOL_162`. No linen, no denim: the paper doesn't say so.

**The table in the code has the paper's numbers in the paper's units** and works out the rest, so that anybody can compare the two.

## Consequences

- **Positive** — Nine fabrics with everything that `TawamiFabric` asks for, and their thickness. Put through the cantilever test, a pull and a shear, a cloth of each gives back what the paper printed (`tests/fabric.tcyr`).
- **Positive** — The paper also measured how each of them drapes. That is no input, so it judges the solver against real cloth: off by 0.05 in the mean, where the fabrics reach from 0.22 to 0.65 ([note 015](../architecture/015-how-far-a-drape-can-be-foretold.md)).
- **Negative** — The choice for bending was made for its meaning, but only after the drape had shown that something was wrong: with FAST's bending all nine are too stiff, by 0.13 in the mean. So the comparison is a test of the whole, and not one of this choice.
- **Negative** — Woven fabrics only, most of them of polyester. No knits, no silk, no pure cotton.
- **Negative** — How a fabric resists twist wasn't measured. The library takes the geometric mean of the two bendings.
- **Neutral** — When dravya takes fabrics (S1), these move there.

## Alternatives considered

- **All of FAST**: see above. **All of KES-F**: the drape is as good, 0.05, but the stretch belongs to loads that a cloth hardly ever sees.
- **The mean of both**, or a factor that fits the drape: numbers that nobody measured.
- **The ten of Wang, O'Brien and Ramamoorthi**: no terms of use were found. ***Fabric 101***: CC BY-NC, which doesn't go with the GPL.
- **A field for the thickness in `TawamiFabric`**: programs that fill it in by themselves would leave it empty. `tawami_fabric_thick` says it.
