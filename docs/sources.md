# Sources

The methods that tawami's code will follow. A function names its source in its comment. The papers are read when their phase begins.

| Method | Source | Phase |
|---|---|---|
| The solver | Macklin, Müller and Chentanez, *XPBD: Position-Based Simulation of Compliant Constrained Dynamics*, 2016 | 1.1 |
| Many small steps | Macklin and others, *Small Steps in Physics Simulation*, SCA 2019 | 1.1 |
| The second calculation, and the resting place | Newton's method on the energy; Baraff and Witkin, *Large Steps in Cloth Simulation*, SIGGRAPH 1998 | 1.1, 1.3, 2.2 |
| The last calculation: shift, rods, correction for curves | Nocedal and Wright, *Numerical Optimization*, second edition, 2006 | 1.3 |
| Its system of equations | Davis, *Direct Methods for Sparse Linear Systems*, SIAM 2006, chapter 4 | 1.3 |
| The order of its points | George and Liu, *An Automatic Nested Dissection Algorithm for Irregular Finite Element Problems*, SIAM Journal on Numerical Analysis 15(5), 1978 | 1.3 |
| How high a strip stands | Greenhill, *Determination of the greatest height consistent with stability that a vertical pole or mast can be made*, Proceedings of the Cambridge Philosophical Society 4, 1881; the constant 7.837 as in Wierzbicki, *Structural Mechanics* | 1.3 |
| Learning slower than the drag | Routh's rule for equations of the third degree; Åström and Murray, *Feedback Systems*, on integral control | 1.1 |
| Bending | A beam's and a plate's energy, as in Timoshenko and Woinowsky-Krieger, *Theory of Plates and Shells*, 1959; the rule itself is ours ([ADR 0012](adr/0012-bending-is-a-distance.md)) | 1.2 |
| Bending, tried and not used | Bergou, Wardetzky, Harmon, Zorin and Grinspun, *A Quadratic Bending Model for Inextensible Surfaces*, SGP 2006 ([note 005](architecture/005-the-usual-rules-of-bending.md)) | 1.2 |
| Rubbing | Coulomb's law. A rope around a bar: Euler, *Remarques sur l'effet du frottement dans l'équilibre*, Memoirs of the Berlin Academy, 1769: e^(rub·angle), for a rope made of links in the form that statics gives for each of its corners (`tests/touch.tcyr`) | 1.4 |
| Contact | the plane at the nearest place, as for any two convex bodies; ours in its use here ([ADR 0014](adr/0014-contact-is-a-plane.md)) | 1.4 |
| The resting place with contact: props that learn | Hestenes, *Multiplier and Gradient Methods*, Journal of Optimization Theory and Applications 4, 1969; Powell, *A Method for Nonlinear Constraints in Minimization Problems*, in *Optimization*, 1969; with rubbing: Simo and Laursen, *An Augmented Lagrangian Treatment of Contact Problems Involving Friction*, Computers & Structures 42(1), 1992 ([ADR 0018](adr/0018-props.md)) | 2.2 |
| A strip over the edge of a table | the equation of a beam, as for bending; worked out in `tests/held.tcyr` | 2.2 |
| How far a known force may go in a step | the fastest swing of a chain of points, and the limit of steps that go by where things were: Hairer, Lubich and Wanner, *Geometric Numerical Integration*, second edition, 2006 ([note 011](architecture/011-a-known-force-can-build-up.md)) | 2.2 |
| Where a point of a cloth looks | Thürmer and Wüthrich, *Computing Vertex Normals from Polygonal Facets*, Journal of Graphics Tools 3(1), 1998, as in katachi | 1.6 |
| Cloth on cloth: the two kinds of pairs, rubbing | Bridson, Fedkiw and Anderson, *Robust Treatment of Collisions, Contact and Friction for Cloth Animation*, SIGGRAPH 2002 | 2.1 |
| One plane for each small step | Lewin, *Cloth Self Collision with Predictive Contacts*, GDC 2018 | 2.1 |
| Each side and corner belongs to one face | Curtis, Tamstorf and Manocha, *Fast Collision Detection for Deformable Models using Representative-Triangles*, I3D 2008, as described by Lewin | 2.1 |
| Where two parts are nearest | Ericson, *Real-Time Collision Detection*, 2005, 5.1.5 and 5.1.9 | 2.1 |
| That nothing passes | ours: a direction that separates two parts at both ends of a small step ([ADR 0017](adr/0017-cloth-on-cloth.md)). Related: Chen and others, *Offset Geometric Contact*, SIGGRAPH 2025, and *Divide and Truncate*, SIGGRAPH 2026, of which only the slides were read | 2.1 |
| The nearest place, in the tests | Frank and Wolfe, *An Algorithm for Quadratic Programming*, Naval Research Logistics Quarterly 3, 1956 | 2.1 |
| Wind on a plate at any angle | Hoerner, *Fluid-Dynamic Lift* and *Fluid-Dynamic Drag*, as in Lindenburg, *Investigation into Rotor Blade Aerodynamics*, ECN-C--03-025, 2003, §2.2 and §2.3.1 ([ADR 0021](adr/0021-the-air-meets-plates.md)); a square plate measured: Ortiz, Rival and Wood, *Forces and Moments on Flat Plates of Small Aspect Ratio*, Energies 8(4), 2015 | 3.3 |
| Wind on a rope | the cross-flow principle: Relf and Powell 1917, in Divaret, Cadot, Moussou and Doaré, *Normal forces exerted upon a long cylinder oscillating in an axial flow*, Journal of Fluid Mechanics 752, 2014 | 3.3 |
| The resting place in a wind | Anderson, *Iterative Procedures for Nonlinear Integral Equations*, Journal of the ACM 12(4), 1965; Walker and Ni, *Anderson Acceleration for Fixed-Point Iterations*, SIAM Journal on Numerical Analysis 49(4), 2011 | 3.3 |
| The decomposition in packs | Duff and Reid, *The Multifrontal Solution of Indefinite Sparse Symmetric Linear Equations*, ACM Transactions on Mathematical Software 9(3), 1983; Liu, *The Multifrontal Method for Sparse Matrix Solution*, SIAM Review 34(1), 1992 | 3.4 |
| Leaving out smooth stretches of cloth in the search | our own bound ([ADR 0024](adr/0024-tiles-say-who-is-near.md)); the idea of leaving them out: Volino and Magnenat Thalmann, *Efficient self-collision detection on smoothly discretized surface animations using geometrical shape regularity*, [Computer Graphics Forum 13(3), 1994](https://diglib.eg.org/handle/10.2312/6897) | 3.4 |
| Tests from the laboratory | Romero and others, *Physical Validation of Simulators in Computer Graphics*, ACM Transactions on Graphics 40(4), 2021 | 1.2, 2.1 |
| The numbers of nine fabrics, and how they drape | Petrak, Mahnić Naglić, Rogale and Geršak, *Analysis of Polygonal Computer Model Parameters and Influence on Fabric Drape Simulation*, [Materials 14(21), 2021, 6259](https://doi.org/10.3390/ma14216259), CC BY 4.0 ([ADR 0025](adr/0025-each-number-from-the-right-instrument.md)) | 3.2 |
| Bending of a fabric, measured by a strip that hangs | ASTM D1388, the cantilever test; its angle of 41.5 degrees agrees with the equation of a thin beam, 41.487 (`tests/fabric.tcyr`) | 3.2 |
| A cube that follows its mean deformation, and what keeps it from buckling | Flanagan and Belytschko, *A Uniform Strain Hexahedron and Quadrilateral with Orthogonal Hourglass Control*, International Journal for Numerical Methods in Engineering 17, 1981; so that bending comes out right: Belytschko and Bindeman, *Assumed Strain Stabilization of the Eight Node Hexahedral Element*, Computer Methods in Applied Mechanics and Engineering 105, 1993, of which the abstract was read. The two numbers are ours ([ADR 0028](adr/0028-cubes-not-tetrahedra.md)) | 4.1 |
| Rubber's law | the solid of Neo and Hooke, as in any textbook; its change of volume: Ciarlet and Geymonat, *Sur les lois de comportement en élasticité non linéaire compressible*, Comptes Rendus de l'Académie des Sciences 295, 1982 ([ADR 0029](adr/0029-rubbers-law-cube-by-cube.md)). Known from later works that use it; the paper itself wasn't read | 4.2 |
| The same, tried and not used | Smith, de Goes and Kim, *Stable Neo-Hookean Flesh Simulation*, ACM Transactions on Graphics 37(2), 2018; Macklin and Müller, *A Constraint-based Formulation of Stable Neo-Hookean Materials*, MIG 2021. The formulas are as they are commonly given; the papers weren't read | 4.2 |
| How a cube is turned: the rotation nearest to F | Higham, *Computing the Polar Decomposition—with Applications*, SIAM Journal on Scientific and Statistical Computing 7(4), 1986 | 4.2 |
| The directions in which the masses of a cube move by themselves | Jacobi, *Über ein leichtes Verfahren, die in der Theorie der Säcularstörungen vorkommenden Gleichungen numerisch aufzulösen*, Journal für die reine und angewandte Mathematik 30, 1846 | 4.2 |
| Slopes from complex numbers, in the second calculation | Squire and Trapp, *Using Complex Variables to Estimate Derivatives of Real Functions*, SIAM Review 40(1), 1998 | 4.2 |
| How a bar swings and how sound runs through it | the first number of a clamped beam, 1.8751, and √(E/ρ), as in Timoshenko, *Vibration Problems in Engineering* | 4.2 |
| Sums of polynomials over a triangle | Dunavant, *High Degree Efficient Symmetrical Gaussian Quadrature Rules for the Triangle*, International Journal for Numerical Methods in Engineering 21, 1985, the rule with six places; checked with 50 digits | 4.1 |
| A ball between two plates | Hertz, *Über die Berührung fester elastischer Körper*, Journal für die reine und angewandte Mathematik 92, 1881. How the force on the other plate moves the place: Boussinesq's answer for a force on an elastic half-space, on the line of the force. Both as in Timoshenko and Goodier, *Theory of Elasticity*; put together here (`tests/soft-touch.tcyr`) | 4.3 |
| Which way leads out of a solid, and more than one way that separates | ours ([ADR 0030](adr/0030-a-solid-touches-with-its-surface.md)) | 4.3 |
| What stays of a bend | Gardiner, *The Springback of Metals*, Transactions of the ASME 79, 1957, pages 1 to 9; the moment behind it follows from fibres that are elastic up to a limit, and is worked out again in `tests/bent.tcyr` | 5.1 |
| Bending to and fro | the rules that go by the names of Masing and Madelung, for a curve that is followed at twice its size after a turn. Their papers weren't looked up; the law is checked against a section of fibres, which knows none of these rules | 5.1 |
| How a mesh of a sheet flows | the rule of von Mises for a plane; Simo and Taylor, *A return mapping algorithm for plane stress elastoplasticity*, International Journal for Numerical Methods in Engineering 22, 1986, pages 649 to 670. That its stiffness is taken with the masses is ours ([ADR 0031](adr/0031-a-sheet-remembers-its-bends.md)) | 5.1 |
| The measure for a crease | ours: 4·tan(q/4) and sin(q/2), so that the first mistake of each goes against that of the other | 5.1 |
| How a bar bends and twists, and a block hangs | Saint-Venant; Timoshenko and Goodier, *Theory of Elasticity*, section 102 | 4.1 |

The [plan](development/plan.md#10-methods) has links, and the sources of the later milestones.
