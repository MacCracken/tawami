# Probes

Throwaway programs that answered the questions of M0. They are no part of the library, and M1 replaces them. The answers are in the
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
| `build/sand3d 12 100`: 12³ grains, 100 steps | P4: time for a grain | Linux |
| in `drape/`: `cyrius build`, then `build/drape 60 20 0 4 cloth.glb` | the first trial: a cloth on a stool | `katachi-view` for the picture |
