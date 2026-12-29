# Fabrics

Nine woven fabrics with numbers from a laboratory. [`napkin.cyr`](../examples/napkin.cyr) uses one.

```cyrius
var f: TawamiFabric;
tawami_fabric(TAWAMI_WOOL_162, &f);
var cloth = tawami_cloth(&w, &corner, &side, &down, 40, 40, &f);
tawami_thick(&w, cloth, 41 * 41, 0.5 * tawami_fabric_thick(TAWAMI_WOOL_162));
```

| Name | What it is | g/m² | Thick, mm | It hangs |
|---|---|---|---|---|
| `TAWAMI_POLYESTER_TWILL_135` | polyester, twill 3/1 | 135 | 0.41 | very softly |
| `TAWAMI_POLYESTER_84` | polyester, plain | 84 | 0.36 | very softly, and stretches along its weft |
| `TAWAMI_POLYESTER_VISCOSE_TWILL_286` | polyester with viscose and elastane, twill 2/1 | 286 | 0.90 | softly, and stretches both ways |
| `TAWAMI_WOOL_162` | wool, plain | 162 | 0.44 | softly |
| `TAWAMI_WOOL_TWILL_179` | wool with polyester and elastane, twill 2/1 | 179 | 0.54 | softly |
| `TAWAMI_POLYESTER_160` | polyester, plain | 160 | 0.60 | in between |
| `TAWAMI_POLYESTER_178` | polyester with elastane, plain | 178 | 0.51 | in between |
| `TAWAMI_COTTON_TWILL_253` | cotton with polyester and elastane, twill 2/1 | 253 | 0.98 | rather stiffly |
| `TAWAMI_POLYESTER_VISCOSE_367` | polyester with viscose, plain | 367 | 2.42 | stiffly |

The last column is what the paper measured in a drape tester, from 0.22 to 0.65. How near a simulated cloth comes to that is in [note 015](../architecture/015-how-far-a-drape-can-be-foretold.md). The warp is `along` and lies along `side`.

`tawami_fabric_text` says what a fabric is, for a menu. With `tawami_fabrics()`, the largest number there is, a program can go through all of them.

**Where they are from**: Petrak, Mahnić Naglić, Rogale and Geršak, *Analysis of Polygonal Computer Model Parameters and Influence on Fabric Drape Simulation*, [Materials 14(21), 2021, 6259](https://doi.org/10.3390/ma14216259), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The units were changed, and two numbers that look like misprints
([ADR 0025](../adr/0025-each-number-from-the-right-instrument.md)). Whoever passes the numbers on names the paper; the bundles do.

## How fine

A mesh should be half as long as the bending length or less, or the folds come out wrong. That is (`bend_along`/(9.81 · `mass`))^(1/3) metres: 10 mm for the lightest fabric here and 21 mm for the heaviest along the warp, and 7 to 14 mm along the weft. A game may take fewer; the cloth then looks stiffer than it is.

## A fabric of your own

`TawamiFabric` has six numbers, and a laboratory's report has them in other units:

| Number | From FAST | From KES-F |
|---|---|---|
| `mass`, kg/m² | the weight in g/m², over 1000 | the same |
| `along`, `across`, N/m | 98.07/(E100/100), E100 in % for warp and weft | 490.35/(EMT/100), at a load that cloth hardly ever sees |
| `shear`, N/m | G as it is, or 123/EB5 | G in cN/(cm·degree), times 57.3 |
| `bend_along`, `bend_across`, N·m | B in µN·m, over 1,000,000. It has the rubbing between the threads in it, and was 2.2 to 4.3 times as much as by KES-F for the fabrics above | B in cN·cm²/cm, over 10,000 |

**Without a laboratory**, a ruler and a scale give the bending (ASTM D1388): push a strip of the cloth over the edge of a table until its end lies 41.5 degrees below the edge. Half of what sticks out is the bending length c, and B = 9.81 · `mass` · c³. As with FAST, that is rather too much.
