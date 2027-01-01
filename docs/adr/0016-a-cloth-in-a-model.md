# 0016 — A cloth in a model has the triangles that touched, and its layers stay within its thickness

**Status**: Accepted
**Date**: 2026-12-28

## Context

A cloth at rest is a net of points. A model needs a surface: seen from both sides, with a texture, and often with a thickness. The library has made sure that the
threads and faces of the cloth stay out of every body ([ADR 0015](0015-threads-and-faces-are-held.md)). The model must not lose that again.

katachi is the modeler, and hisab comes with it: 4.6 MB of source. A game must not have to compile them, and a program that wants only `tawami_rest` shouldn't have to either.

## Decision

**`tawami_to_katachi` makes one part of a katachi model from one cloth**, in the second bundle.

**It takes the triangles that touch.** A mesh is cut in the model as it is in the world. If the model cut it the other way, an edge would show again.

**A thickness is two layers and a rim.** Each point goes half the thickness out and in, along the normals of the triangles around it, each weighted by its angle, as katachi weights them for light. No point goes further, not
even in a fold. So every place of a layer is at most half the thickness from its place in the cloth, and a cloth that keeps that distance (`tawami_thick`) has a layer that lies on the body and is nowhere in it.

**Where the fold is sharp, a point looks halfway** (since 0.7.0). The mean of the normals can look to the back of one of the triangles there, and then the two layers go through each other. Such a point looks to where it is as far in front of all its triangles as it can be. That way is one normal, halfway between two, or as far from each of three, so it is found exactly, among 92 at the most. A cloth that is folded flat leaves it 1.4 degrees of room, which no search by steps finds.

**Without a thickness it is one layer**, and its material becomes two-sided.

**The texture follows the threads**: u along the cloth's `side`, v along its `down`, measured in metres of the fabric while nothing pulls. The rim repeats the border of the cloth, so a print ends where the cloth does.

**What can't be made stops both sides.** The world says why, and the model has an error with the same words (`katachi_refuse`, since 0.7.0), so that it isn't written without its cloth. A fold that is too tight for the thickness is such a case.

**The dependency is optional.** `[deps.katachi]` is resolved only with the feature `model`, so a game never gets it. At first tawami's source named nothing of katachi's but
functions, and the second bundle compiled without it. That ended with 0.4.0: `tawami_rind_to_katachi` uses a constant of katachi's, and since 0.7.0 a type as well. **Every program with the second bundle lists hisab and katachi.**

## Consequences

- **Positive** — Whatever the world kept outside is outside in the model. In 400 random worlds no layer was nearer to a body than its cloth.
- **Positive** — A flat cloth has the volume of a board, to twelve digits. katachi's check finds no hole, no wrong side and no face without a texture in 1,452 crumpled cloths.
- **Negative** — In a fold the cloth is thinner than it should be, by the cosine of half the angle between two meshes: 2 % where they meet at 22.5 degrees, 29 % at a right angle.
- **Negative** — A program that wants only `tawami_rest` needs katachi and hisab as well. Until 0.3.0 it did without.
- **Negative** — Nothing checks that `m` is a mesh of katachi, as its type isn't named.
- **Negative** — A corner can be crumpled so that no way is in front of all its triangles. Of 1,469 random cloths that were thrown about and didn't go through themselves, the layers of 12 crossed for that reason or a like one, and those of 58 with the mean alone.
- **Neutral** — From behind, a print is mirrored, as on thin cloth.

## Alternatives considered

- **Points that go further out in a fold**, so that the thickness is right on both sides of it. Then a layer would enter the body under the fold.
- **A layer on one side only.** Simpler, but one side of the cloth would be off by a whole thickness.
- **Weights by area, or none.** Then the direction would depend on which way a mesh is cut.
- **Four corners to a face**, as katachi's own shapes have. katachi would then choose the cut.
- **A third bundle** with this function alone, as brahmanda and dravya have for their neighbours. [ADR 0007](0007-two-bundles.md) had decided for two, and with the type left out nobody pays for it.
