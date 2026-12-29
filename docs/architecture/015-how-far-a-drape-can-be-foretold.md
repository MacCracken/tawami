# 015 — How far a drape can be foretold

Cusick's drape tester holds a round piece of fabric, 30 cm wide, between two discs of 18 cm. The rest hangs down in folds. Light from above casts its shadow, and the coefficient says how much of the ring outside of the discs is in shadow: 1 for a board, 0 for a cloth that hangs straight down. Petrak and others
measured it for the nine fabrics that tawami has ([ADR 0025](../adr/0025-each-number-from-the-right-instrument.md)). `programs/drape.cyr` does the same with the library, in about a minute:

| Fabric | Measured | Net of 5 mm | Net of 3.75 mm |
|---|---|---|---|
| polyester, twill, 135 g/m² | 0.222 | 0.255 | 0.249 |
| polyester, 84 | 0.227 | 0.242 | 0.227 |
| polyester with viscose, twill, 286 | 0.285 | 0.230 | 0.226 |
| wool, 162 | 0.319 | 0.327 | 0.320 |
| wool, twill, 179 | 0.348 | 0.270 | 0.270 |
| polyester, 160 | 0.403 | 0.395 | 0.400 |
| polyester, 178 | 0.442 | 0.432 | 0.448 |
| cotton, twill, 253 | 0.548 | 0.393 | 0.374 |
| polyester with viscose, 367 | 0.647 | 0.564 | 0.572 |

Each number is the mean of two runs that begin differently by half a millimetre. They are off by 0.05 in the mean, and by 0.04 too low together; the correlation with the measured ones is 0.92. Five of the nine are within 0.03. There are 6 to 10 folds; the paper doesn't count them.

**The solver is not what is left over.** A finer net changes a coefficient by 0.02 at most, and so does another beginning. Whether the cloth may touch itself changes less than 0.01. What does count is the input, tried on nets of 5 mm:

| Instead | The coefficient changes by |
|---|---|
| bending from FAST, 2.2 to 4.3 times as stiff, all nine | +0.12 to +0.25 |
| a third of the shear, three of the fabrics | −0.05 to −0.06 |
| a tenth of the resistance against twist, which nobody measured, the same three | −0.01 to −0.04 |
| a tenth of the stretch, the same three | −0.01 to −0.03 |

So two good instruments that measure the same piece of cloth move its drape further than anything the library does. **With numbers like these a drape is foretold to about 0.05, and to 0.16 at worst.** The worst here is the twill of cotton. Its warp bends 0.23 times as stiffly by KES-F as by FAST, where the others have 0.36 to 0.45. With FAST's numbers it has 0.64, which is 0.10 too much, and now 0.16 too little.

For comparison, the paper simulated the same tests with a program for clothes. With numbers from KES-F it is off by 0.06 to 0.11 in the mean, and with those from FAST by 0.06 to 0.25, depending on the size of its meshes. For the first fabric it says 0.11 with meshes of 2 mm and 0.53 with 8 mm.

What follows:
- **The net has to be fine enough for the folds.** With meshes of 1 cm a soft fabric has 4 to 7 folds, now these, now those, and up to 0.13 more shadow than with 5 mm. A fold of a fabric with the bending length c = (B/weight)^(1/3), 7 to 21 mm here, wants meshes of c/2 or less.
- **How the middle is held counts as much.** With only the points between the discs held, a ring under a small load sinks by 1.14 to 1.55 times what the formula of a plate says, on nets of 2.5 to 10 mm, because the last bend at a held point belongs half to what holds it and a thread meets the rim anywhere between two points. With the points up to three quarters of a mesh further out held as well, it is 8 hundredths off on a net of 1 cm, and 1 or 2 on nets of 5 to 8 mm (`tests/drape-tester.tcyr`).
- A cloth that hangs out from between two bodies with hardly any play, 0.1 mm or less, doesn't come to rest in tawami: some tenths of a newton are left. Hold its points instead, as here.
- Whoever has numbers from a laboratory asks which instrument they are from ([guide](../guides/fabrics.md#a-fabric-of-your-own)).

Measured on 2026-12-29.
