# tawami: plan

> **ACCEPTED, 2026-12-28**: the maintainer took D1 to D11 as proposed, the name, a cloth on katachi's stool as first use, and pravash's part among them.
> **M0 is done**: the repository exists, the decisions are [ADRs](../adr/README.md), and the four [probes](#probes) are answered. One of them corrected
> this plan (§1.3) and led to D12, which the maintainer accepted the same day. The [roadmap](roadmap.md) has the phases up to 1.0.0.

**In one sentence:** a Cyrius library that moves things which bend, stretch, dent and tear: cloth and rope first, then rubber and other soft solids,
with real materials' numbers.

---

## 1. What it is

### 1.1 The gap

impetus's roadmap has said it since the Rust days, under "out of scope": *soft bodies and deformable meshes → a separate library; cloth and rope as
mass-spring networks → a separate library*. That library does not exist. Checked in the sources of the local repositories on 2026-12-28.

| What a thing does | Owner | State |
|---|---|---|
| **It stays in one piece and gives way: cloth, rope, rubber, leather, a sheet that dents, until it tears** | **this library** | **nothing there** |
| It is rigid | impetus 2.1.0 | done; in 3D without hinges |
| It flows: water, mud | pravash | water as particles in 3D. Its sand in 3D is for what is computed beforehand |
| It is grains: sand, gravel, snow | **tawami**, since 0.5.0 | grains as points, for games (§5) |
| How stiff, how strong, when it yields or breaks | dravya 2.2.0 | 13 solids, all with a source, and the laws. It moves nothing. **No fabrics** |
| Its shape before anything happens | katachi | done for shapes |
| How it looks, how it sounds | hada and soorat; garjan 2.9.0 | hada's cloth is planned (its 6.3). garjan has a flag, a cape, a sail and a tarp to listen to |
| Wind, heat | pavan, ushma | done |

### 1.2 How it is used

As a tool for models, where nothing has to be fast. A sketch, no code that exists:

```cyrius
var cloth = tawami_cloth(w, 0.9, 0.9, 60);            # metres, and points along a side
tawami_fabric(w, cloth, TAWAMI_LINEN);                # mass, stretch, shear and bending, each measured
tawami_place(w, cloth, 0.0, 0.47, 0.0);
tawami_disc(w, 0.0, 0.43, 0.0, 0.2, 0.04);            # the seat of the stool
tawami_settle(w, 2.5);                                # seconds
tawami_to_katachi(w, cloth, m, "cloth");              # a part of the model, like any other
```

In a game the same calls run a little at a time, with `tawami_step(w, dt)`.

### 1.3 Tried

With throwaway programs on 2026-12-28 (`scripts/probes/`): cyrius 6.7.24, about 90 lines for the solver (D5). A cloth of 0.9 m falls on a stool and hangs in
folds, as it should.

![A red cloth on a stool, from six sides](../images/m0-cloth.png)

**The same everywhere.** The file has the same bytes on x86_64, aarch64 (qemu) and Windows (wine). It costs nothing here: the solver needs only + − × ÷ and
√, which every processor rounds the same way ([note 003](../architecture/003-same-bits-for-free.md)).

**How right is it?** What rests has an exact answer. Each case was left alone for 12 seconds and compared with a second calculation, which looks for the
place without forces by Newton's method. The largest distance of a point from its right place:

| Small steps in a frame of 1/60 s | Tape of 1 m, hung up | Cloth of 0.48 m, hung up at two corners | Strip of 4 cm that bends, points 8 mm apart | 4 mm apart | 2 mm apart |
|---|---|---|---|---|---|
| 5 | 20.7 mm | 43.8 mm | 1.40 mm | 10.3 mm | 28.8 mm |
| 20 | 1.29 mm | 7.7 mm | 0.090 mm | 1.6 mm | 10.8 mm |
| 80 | 0.081 mm | 0.67 mm | 0.0056 mm | 0.11 mm | 2.1 mm |
| 320 | | | 0.00035 mm | 0.0070 mm | 0.15 mm |

- **In the end, four times as many steps make it sixteen times better**, in every case.
- **But "in the end" comes later, the finer the points are.** Where bending matters, halving their distance makes the mistake about twenty times as large. A
  fine cloth with few steps is not a more accurate one. The first draft of this plan had only the tape, and drew too good a picture
  ([note 001](../architecture/001-finer-needs-more-steps.md)).
- The second calculation leaves a force of 1e-13 N. That led to D12.

**Mended for what rests, in phase 1.1**: springs learn what they have to hold while a world settles, and all of these mistakes go to nothing
([ADR 0011](../adr/0011-springs-learn.md)). The table stays true for what moves. Phase 1.2 found two cases where learning isn't enough, so D12 is still needed: very stiff or fine
bending, which settles slowly, and wrinkles, which need short steps to rest at all ([note 007](../architecture/007-wrinkles-need-short-steps-to-rest.md)). Phase 1.3 brought it: `tawami_rest`.

**How fast is it?** On a Ryzen 7 5800H (8 cores) that had much other work, so these are upper limits; the best of 30 to 60 frames:

| Points | Springs | 1 thread | 2 | 4 | 8 |
|---|---|---|---|---|---|
| 32 × 32 | 5,826 | 8.8 ms | 4.7 ms | 2.3 ms | |
| 64 × 64 | 23,938 | 35 ms | 18 ms | 9.4 ms | 4.8 ms |

for 20 small steps, without contact. The bits are the same for every number of threads. When another program takes one of the cores, all threads wait for the
one that lost it: then the middle frame of the run with 8 took 71 ms in place of 5.

**What went wrong** and belongs into the tests:
- The first cloth was shot off the stool. A point that had slipped under the seat was pushed out through the top, and the push counted as speed. Now contact
  pushes to the nearest side and adds no speed ([note 002](../architecture/002-contact-adds-no-speed.md)).
- The seat's edge still shows through: only the points of the cloth touch, not what lies between them (phase 1.5).
- Nothing keeps the cloth out of itself (M2).

### 1.4 The mathematics that is there

| Needed for | There | Used |
|---|---|---|
| Distance to simple bodies and to triangles | hisab `sdf_*`, `geo_closest_point_on_triangle`, `geo_segment_closest_point` | as they are, or their formulas in the inner loop, as each of hisab's vectors takes memory of its own |
| Finding neighbours | hisab `spatial_hash_*`, `bvh_*` | M2 |
| Which triangles share an edge, for bending | hisab `halfedge_from_triangles` | M1 |
| A second calculation to compare with | hisab's sparse matrices (`csr_*`) and solvers (`solve_gmres_checked`, `solve_bicgstab_checked`, conjugate gradients) | not used: too slow for a cloth ([ADR 0013](../adr/0013-a-solver-of-its-own.md)). The tests have a full system, and D12 a direct solver |
| Angles, logarithms | ganita, correctly rounded | outside the inner loop |
| What a solid is made of | dravya's materials: density, Young's modulus, Poisson's ratio (`tawami_from_dravya`). Its `dravya_neo_hookean_*` for the test only, as the law is needed for each cube in each small step | M4 |
| Filling a shape | — | nothing is needed: M4 lays a lattice of cubes over the shape ([ADR 0028](../adr/0028-cubes-not-tetrahedra.md)) |

---

## 2. Decisions

| # | Question | Accepted | Not chosen |
|---|---|---|---|
| **D1** | Home | **A repository of its own**, as impetus's roadmap says | impetus: its scope excludes it. pravash: things that flow have no shape to go back to, and need another method. dravya: it computes numbers and has no time |
| **D2** | Name | **tawami** (撓み, Japanese: how far something gives way under a load; engineers call the sag of a beam so). It fits cloth and solids. Nothing of that name in the AUR, on PyPI, npm or crates.io | shinari (撓り, the springy bend): free. hizumi (歪み, strain): free, but also "distortion". nuno (布, cloth): only half of it, and taken on npm |
| **D3** | **First user** | **katachi and hada: the stool wears a cloth**, in the linen of hada's 6.3 once that is there. No game is needed, and no speed | kiran: its port comes first. mine-cart's whip: whole numbers only, and its step 8 is not begun. Super Plumber Twins: a scaffold |
| **D4** | One library or two | **One.** Cloth, rope and solids are points held together by rules, moved by one solver, and they touch each other | Cloth alone: the second library would copy the solver |
| **D5** | Method | **XPBD with many small steps**: stable, simple, stiffness in real units, and with enough steps its mistake shrinks as §1.3 shows. impetus's Rust version had it as an experiment, for stiff joints; the port left it out | Large steps with a system of equations (Baraff and Witkin): fewer steps, each far dearer. It serves as the second calculation in the tests |
| **D6** | **What "accurate" means here** | **The same bits on every target. And for every quality a stated, measured mistake against exact answers**, which shrinks as steps are added; more steps are always allowed. A whole cloth has no exact answer, as kiran's plan says of all simulations (its D2) | "Looks right": can't be tested. 1 ulp: can't be reached by any solver |
| **D7** | Numbers of materials | **Measured, in SI units, each with its source.** Solids from dravya. Fabrics too, once dravya takes them (S1), and here until then | Knobs from 0 to 1, as in most games |
| **D8** | Speed | **Threads, with the same bits for any number of them**: the cloth is cut into strips, always the same ones; first all strips at once, then all seams at once ([ADR 0006](../adr/0006-strips-for-threads.md)), and contacts in rounds ([ADR 0020](../adr/0020-contacts-in-rounds.md)). A graphics card later, if asked for | Only one core: M3's goal is out of reach |
| **D9** | Two bundles | `dist/tawami.cyr`: the solver, no other library. `dist/tawami-model.cyr`: from and to katachi, and materials from dravya | One: every game would compile a modeler |
| **D10** | **Sand and snow** | **Grains are points of this library**, for games ([ADR 0035](../adr/0035-grains-are-points-of-this-library.md)). Decided on 2026-12-30; before, this was to be pravash's part | A method on a grid: too slow for a game by a factor of ten and more |
| **D11** | License, toolchain | GPL-3.0-only; cyrius 6.7.24, hisab 3.6.0, dravya 2.2.0, pravash 2.1.0, impetus 2.1.0, as they are now | — |
| **D12** | **The resting place** (accepted later, 2026-12-28) | **When a cloth has come to rest, a last calculation takes it to where no force is left that rubbing doesn't hold** ([ADR 0010](../adr/0010-the-resting-place.md)): Newton's method, as in the second calculation. For models the mistake is then far below a micrometre in place of millimetres, whatever the number of steps. It is in the second bundle, and adds two phases to 0.1.0 | Only more steps: for a fine cloth hundreds in each frame, and still a mistake. Only in the tests, as D5 says |

---

## 3. Start gate

| # | Condition | Today |
|---|---|---|
| G1 | The maintainer accepts §2 | met, 2026-12-28 |
| G2 | One user agrees to use one real cloth (D3) | met, 2026-12-28: a cloth on katachi's stool, with D3 |
| G3 | hisab, dravya and katachi are released in Cyrius | met. A part can already be made point by point, as the trial did |

The gate is open. **Priority:** the kiran port comes first, and before it raasta's audit and bridges. ayatsuri, the library for rigs, and this one don't need each
other before M7.

---

## 4. Milestones

Each ends with its tests on x86_64, aarch64 and Windows, `cyrius audit`, benchmarks and the CHANGELOG. **M1 and M2 are the first release, 0.1.0.**

| | Work | Done when |
|---|---|---|
| **M0 Preparation** ✅ | Repository from `cyrius init`, the decisions as ADRs, the probes below | done, 2026-12-28 |
| **M1 A cloth** | stretch along both threads, shear, bending; rope; points held fast; ball, box, disc, capsule and floor; contact between the points as well; into a katachi model | the tape, a hanging chain and a strip that bends under its own weight are within the stated mistakes at the stated distance of points, the resting place is found without contact, and the stool wears a cloth without its edge showing |
| **M2 Cloth on cloth** | thickness, rubbing, no passing through itself | a cloth dropped in a heap has no crossing triangles, counted by a second program; the cloth on the stool rests with no force that rubbing doesn't hold |
| **M3 Real fabrics, in real time** | six fabrics or more with sources; wind; threads; sleep when nothing moves | 1,024 points with 20 small steps take 4 ms or less on eight cores, with the same bits as on one |
| **M4 Soft solids** | a lattice of cubes in any closed shape (tetrahedra in the first plan, [ADR 0028](../adr/0028-cubes-not-tetrahedra.md)), rubber's law, dravya's numbers | a rubber block pressed together, and one that hangs, agree with their formulas; the shape's surface follows |
| **M5 Dents and tears** | what stays bent, and what parts, at dravya's limits | a steel strip bent too far springs back as far as the formula says; a cloth tears where it is pulled hardest |
| **M6 Grains and snow** | grains as points (§5), that meet cloth and solids, and stick when they are wet or snow | dry sand poured out rests at the angle that was said, in 3D; a cloth carries a heap of it |
| **M7 In the engine** | after kiran's port: a component, impetus's bodies pushed back, soorat draws a mesh that changes, garjan hears it; clothes on a figure of ayatsuri | a flag in a kiran scene blows in pavan's wind, and a ball thrown at it stops |
| **M8 Hair** (added 2026-12-30, by the maintainer) | some hundreds of strands with a shape that lead the many that are drawn, in contact with a head, and with each other by a grid | a head of 300 leading strands turns, and nothing is in the head, longer by more than 1 %, or slower than 2 ms ([roadmap](roadmap.md#060--hair)) |
| 0.8.0, 0.9.0, 1.0.0 | hardening, freeze and stable, as in katachi's roadmap | two users: katachi, and kiran or the frontend |

**Releases:** 0.1.0 M1 and M2, 0.2.0 M3, 0.3.0 M4, 0.4.0 M5, 0.5.0 M6, 0.6.0 M8, 0.7.0 M7: hair comes before the engine since 2026-12-30, as it waits for nobody. The [roadmap](roadmap.md) cuts them into phases.

### Probes

Run on 2026-12-28 with cyrius 6.7.24, on a Ryzen 7 5800H that had much other work. The programs are in `scripts/probes/`.

| # | Question | Answer |
|---|---|---|
| P1 | How fast is it, and what do eight threads bring? | **7.3 times as fast with eight**, 35 ms to 4.8 ms for 64 × 64 points and 20 steps, with the same bits. 1,024 points take 2.3 ms with four, so M3's goal is in reach, contact not counted. On a quiet machine, and with the whole solver in place of springs alone: [`state.md`](state.md#speed), since phase 3.1 |
| P2 | Does the mistake also shrink with the square of the steps for bending and for a cloth in two directions? | **Yes, but only once there are enough steps, and how many that is depends on how fine the cloth is** (§1.3) |
| P3 | Which published measurements of fabrics may be used, and in which units? | **Settled on 2026-12-29 by the maintainer**: the nine woven fabrics of Petrak and others, CC BY 4.0 ([ADR 0025](../adr/0025-each-number-from-the-right-instrument.md)). Wang, O'Brien and Ramamoorthi measured ten, but no terms of use were found. The data of *Fabric 101* are under CC BY-NC, which doesn't go with the GPL |
| P4 | How much slower is pravash's sand in 3D? | **About 2 to 3.5 times**: 3.8 to 7.0 µs for a grain and step in the trial, against 2 µs on pravash's record in 2D. A heap of 1,728 grains spreads as sand does. The angle at which it rests was not measured |
| P5 | Which lattice answers as a solid does? (2026-12-29, before phase 4.1) | **Cubes, not tetrahedra.** A bar of rubber that is two cubes thick bends within 1 % and twists within 2 %. With tetrahedra it is 1.3 to 88 times too stiff ([ADR 0028](../adr/0028-cubes-not-tetrahedra.md)) |
| P6 | How does hair keep its length and its shape? (2026-12-30, phase 8.1) | **Solved strand by strand, with a direction for each link.** Ten small steps in a frame are enough, and 300 strands take 0.2 ms with eight threads in the trial ([ADR 0037](../adr/0037-a-strand-is-solved-whole.md)) |

**More fabrics, if somebody asks for them:** [Polymers 17(15), 2025, 2013](https://doi.org/10.3390/polym17152013), CC BY as well, has one more, a twill of cotton and polyester, by KES-F.

**And there is a way that needs nobody's leave:** the cantilever test (ASTM D1388) takes a ruler, a scale and a strip of cloth. How far it hangs over an edge
and what it weighs give the bending. A tablecloth, a T-shirt and a pair of jeans measured at home would be fabrics with a source. Stretch and shear need a
spring balance as well.

---

## 5. Grains

**Decided on 2026-12-30** ([ADR 0035](../adr/0035-grains-are-points-of-this-library.md)): sand is wanted in games, so grains are small balls in this library's own solver, with contact and rubbing. That is for sand that is poured, dug and kicked up, with tens of thousands of grains
at most on a processor.

| Step | What | Remarks |
|---|---|---|
| **6.2** | Grains among themselves and with bodies | search, contact, rubbing, threads, sleep |
| **6.3** | Grains meet cloth and solids | each pushes the other. A cloth carries a heap |
| **6.4** | Grains that stick | wet sand, and snow that is pressed and breaks |

**Perhaps later**: sand as heights over the ground, which slide where the slope is steeper than it stands, for dunes, tracks and trenches. pravash's shallow water moves heights already. Mud is pravash's too: it has fluids with a yield stress.

What pravash did for this plan before that decision, sand and solids in 3D (its 2.2.0), is there for what is computed beforehand. Neither library needs the other.

---

## 6. Requests to other projects

S2 and S7 are done, in soorat 2.3.0. S5 is made here first, and goes to kiran with the code that was tried. The others haven't been filed. Each is checked against the target's issues first.

| # | Where | Request | Needed by |
|---|---|---|---|
| S1 | dravya | **Fabrics**: mass for an area, stretch along both threads, shear, bending, strength; each with its source. Its materials describe solids only | M3, worked around (D7) |
| S2 | soorat | **Change the points of a mesh.** `SrMesh` can only be made anew, which costs two buffers for each frame. **Done** in soorat 2.3.0: `SrMesh_new_room`, `SrMesh_update` and `SrMesh_update_indices`. kiran 2.0.0 uses them for every shape on its shelf whose `version` has changed | M7 |
| S3 | impetus | **Is this place inside a body, and how deep?** Not needed any more: the shapes that matter are bodies of tawami's own, led to where impetus has them. Filed instead, on 2026-12-31: a crate that was nudged rocks for ever | M7 |
| S4 | garjan | **Cloth that sounds as it moves.** It takes a wind from 0 to 1, and gets how lively the cloth is. That is enough | M7, done without |
| S5 | kiran | **A component for cloth**, and its words for levels. It is made and tried here, against kiran 2.0.0: [the request](kiran-cloth.md) | M7 |
| S6 | hisab | **A direct solver for sparse symmetric systems**, with an order that adds little. Its two solvers for sparse systems creep up to the answer. tawami has one now, which could move there ([ADR 0013](../adr/0013-a-solver-of-its-own.md)) | nothing waits for it |
| S7 | soorat | **Draw strands.** Rows of points with a thickness, each as a ribbon that faces the viewer, with the light of hair (Kajiya and Kay, 1989, or Marschner and others, 2003), and edges that don't flicker. New points in every frame, as in S2. ayatsuri asks for the same (its R13). **Done** in soorat 2.3.0: `SrHairPipeline` and `SrHair`, whose rows are those of `tawami_hair_drawn`. kiran 2.0.0 doesn't use it yet | M8, its phase 8.5, and 7.2 |

---

## 7. Testing

- **Exact answers.** The tape; a hanging chain; a strip that bends; a pressed block; sand at rest.
- **A second calculation.** The same cloth by large steps and a system of equations, driven until nothing changes.
- **Nothing from nothing.** With no wind and no rubbing, energy never grows. The first trial's mistake would have been caught by this.
- **Other people's tests.** Romero and others (2021) publish tests for cloth and rods with contact that were checked in a laboratory.
- **Same bytes** on three targets, and the same bits with 1, 2, 4 and 8 threads.
- **Hostile input.** Points in one place, triangles without area, stiffness 0 and without limit, a step of 0 or of a second.

---

## 8. Not planned

- **Hair one by one**, and fur all over a body. Hair as some hundreds of strands that lead the others is M8 since 2026-12-30. A few strands are rope, today.
- **Rigid things that break into rigid pieces**: cutting the shape is katachi's kind of work, the pieces are impetus's. When somebody asks.
- **Strength of buildings and machines** (finite elements for engineers): the numbers here are for motion, and nobody should build a bridge by them.
- **Sewing patterns**, and knitted cloth thread by thread.
- **A graphics card** before a user needs more than M3 gives.

---

## 9. Risks

| Risk | Handling |
|---|---|
| Too slow for games | threads bring what M3 needs (P1), but contact will cost; the first user needs no speed |
| **A fine cloth with too few steps looks smooth and is wrong** | the number of steps follows from the distance of the points; the library says so when there are too few; D12 for models |
| Cloth that passes through itself is the hardest part, with endless special cases | M2 is about nothing else, and counts crossings with a second program |
| Two new libraries at once, beside the kiran port | nothing here blocks the port; the maintainer says which begins |
| Good numbers for fabrics are rare, and their terms unclear | ask the authors, or measure (P3); fewer fabrics, each with a source |

---

## 10. Methods

To be cited in the code. Titles, authors and years were looked up on 2026-12-28; the papers themselves are read when their milestone begins.

| For | Source |
|---|---|
| The solver (D5) | Macklin, Müller and Chentanez, *XPBD: Position-Based Simulation of Compliant Constrained Dynamics*, 2016 ([PDF](https://matthias-research.github.io/pages/publications/XPBD.pdf)) |
| Many small steps | Macklin and others, *Small Steps in Physics Simulation*, SCA 2019 ([record](https://diglib.eg.org/handle/10.1145/3309486-3340247)) |
| The second calculation | Baraff and Witkin, *Large Steps in Cloth Simulation*, SIGGRAPH 1998 ([page](https://www.ri.cmu.edu/publications/large-steps-in-cloth-simulation)) |
| Bending | Bergou, Wardetzky, Harmon, Zorin and Grinspun, *A Quadratic Bending Model for Inextensible Surfaces*, SGP 2006 ([record](https://diglib.eg.org/handle/10.2312/SGP.SGP06.227-230)). Tried in phase 1.2 and not used: too stiff on a net of threads ([ADR 0012](../adr/0012-bending-is-a-distance.md)) |
| Cloth on cloth | Bridson, Fedkiw and Anderson, *Robust Treatment of Collisions, Contact and Friction for Cloth Animation*, SIGGRAPH 2002 ([PDF](https://www.cs.ubc.ca/~rbridson/docs/cloth2002.pdf)) |
| Measured fabrics | Wang, O'Brien and Ramamoorthi, *Data-Driven Elastic Models for Cloth: Modeling and Measurement*, SIGGRAPH 2011 ([page](https://wanghmin.github.io/publication/wang-2011-dde)) |
| Tests from the laboratory | Romero and others, *Physical Validation of Simulators in Computer Graphics*, ACM Transactions on Graphics 40(4), 2021 ([record](https://hal.archives-ouvertes.fr/hal-03217459v2)) |
| Soft solids | Macklin and Müller, *A Constraint-based Formulation of Stable Neo-Hookean Materials*, MIG 2021 ([PDF](https://matthias-research.github.io/pages/publications/neohookean.pdf)). In the end it was done another way ([ADR 0029](../adr/0029-rubbers-law-cube-by-cube.md)) |
| Sand | Coulomb's law between balls that don't turn. Tests: Janssen, *Versuche über Getreidedruck in Silozellen*, 1895, in Sperl's translation, Granular Matter 8, 2006 ([page](https://arxiv.org/abs/cond-mat/0511618)) |
