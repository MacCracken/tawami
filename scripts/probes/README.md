# Probes

Throwaway programs that answered the questions of M0, one from phase 1.2, two from before phase 4.1, one from phase 4.2, which isn't thrown away, and those of phase 8.1 for hair. They are no part of the library, and M1 replaces them. The answers are in the
[plan](../../docs/development/plan.md#probes).

```sh
cd scripts/probes
cyrius build src/speed.cyr build/speed
cyrius build src/order.cyr build/order
cyrius build src/sand3d.cyr build/sand3d
```

| Run | Answers | Needs |
|---|---|---|
| `build/speed 64 8 30`: 64 × 64 points, 8 threads, 30 frames | P1: time, and the same bits for any number of threads | Linux |
| `python3 order.py`, about 20 s | P2: how the mistake shrinks, against a second calculation by Newton's method | numpy |
| `python3 bending.py`, a few seconds | [note 005](../../docs/architecture/005-the-usual-rules-of-bending.md): why the usual rules of bending don't fit | numpy |
| `build/sand3d 12 100`: 12³ grains, 100 steps | P4: time for a grain | Linux |
| `python3 lattice.py`, about 15 s, and `python3 lattice_cut.py`, 5 s | P5: which lattice answers as a solid does ([ADR 0028](../../docs/adr/0028-cubes-not-tetrahedra.md)) | numpy |
| `python3 slit.py`, a second or two | the other calculation for tearing: how hard a flat net with a slit can be pulled. `tests/rip.tcyr` has its numbers ([ADR 0033](../../docs/adr/0033-a-tear-goes-by-energy.md)) | numpy |
| `python3 solid.py`, about a minute | the second calculation for solids: where bars of rubber, jelly and foam rest, and what a pad needs to be pressed. `tests/rubber-rest.tcyr` has its numbers ([ADR 0029](../../docs/adr/0029-rubbers-law-cube-by-cube.md)) | numpy |
| `python3 hair/hanging.py`, about a minute | the second calculation for hair: where a naturally curved rod hangs, in all its shapes ([note 026](../../docs/architecture/026-hair-is-stiff-in-one-thing-only.md)) | numpy |
| `hair/strands.cpp`, built with `g++` as its head says | which way moves hair ([ADR 0037](../../docs/adr/0037-a-strand-is-solved-whole.md)): six ways side by side, four strands at a time. In C++ because its compiler uses AVX2, and so says what a kernel would cost before there is one | Linux, x86-64 with AVX2 |
| `hair/today.cyr`, built from the top of the repository | how far the ropes of 0.5.0 get as a head of hair | Linux |
| `hair/shots.cyr` and `hair/picture.cpp`, built as their heads say | the picture of hair in [README.md](../../README.md): a small renderer for what `tawami_hair_drawn` gives. Of phase 8.5, and not thrown away | Linux |
| in `drape/`: `cyrius build`, then `build/drape 60 20 0 4 cloth.glb` | the first trial: a cloth on a stool | `katachi-view` for the picture |
