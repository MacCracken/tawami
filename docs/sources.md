# Sources

The methods that tawami's code will follow. A function names its source in its comment. The papers are read when their phase begins.

| Method | Source | Phase |
|---|---|---|
| The solver | Macklin, Müller and Chentanez, *XPBD: Position-Based Simulation of Compliant Constrained Dynamics*, 2016 | 1.1 |
| Many small steps | Macklin and others, *Small Steps in Physics Simulation*, SCA 2019 | 1.1 |
| The second calculation, and the resting place | Newton's method on the energy; Baraff and Witkin, *Large Steps in Cloth Simulation*, SIGGRAPH 1998 | 1.1, 1.3, 2.2 |
| Learning slower than the drag | Routh's rule for equations of the third degree; Åström and Murray, *Feedback Systems*, on integral control | 1.1 |
| Bending | A beam's and a plate's energy, as in Timoshenko and Woinowsky-Krieger, *Theory of Plates and Shells*, 1959; the rule itself is ours ([ADR 0012](adr/0012-bending-is-a-distance.md)) | 1.2 |
| Bending, tried and not used | Bergou, Wardetzky, Harmon, Zorin and Grinspun, *A Quadratic Bending Model for Inextensible Surfaces*, SGP 2006 ([note 005](architecture/005-the-usual-rules-of-bending.md)) | 1.2 |
| Cloth on cloth | Bridson, Fedkiw and Anderson, *Robust Treatment of Collisions, Contact and Friction for Cloth Animation*, SIGGRAPH 2002 | 2.1 |
| Tests from the laboratory | Romero and others, *Physical Validation of Simulators in Computer Graphics*, ACM Transactions on Graphics 40(4), 2021 | 1.2, 2.1 |
| Bending of a fabric, measured | ASTM D1388, the cantilever test | 3.2 |

The [plan](development/plan.md#10-methods) has links, and the sources of the later milestones.
