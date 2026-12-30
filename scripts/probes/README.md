# Probes

Throwaway programs that answered the questions of M0, one from phase 1.2, two from before phase 4.1, and one from phase 4.2, which isn't thrown away. They are no part of the library, and M1 replaces them. The answers are in the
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
| in `drape/`: `cyrius build`, then `build/drape 60 20 0 4 cloth.glb` | the first trial: a cloth on a stool | `katachi-view` for the picture |
