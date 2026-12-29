# tawami

**tawami** (撓み, Japanese: how far something gives way under a load) is a [Cyrius](https://github.com/MacCracken/cyrius) library that moves things which bend,
stretch, dent and tear: cloth and rope first, then rubber and other soft solids, with the numbers of real materials.

> **Status: nothing to use yet.** The decisions are made and the questions of M0 are answered with measurements. The first code comes with M1.

![A red cloth on a stool, from six sides](docs/images/m0-cloth.png)

*The first trial, by a throwaway program of 90 lines. The seat's edge shows through the cloth, and nothing keeps the cloth out of itself. That is what M1 and M2
are for.*

## What it promises

- **The same bits** on x86_64, aarch64 and Windows, and with any number of threads.
- **A stated mistake.** A cloth in motion has no exact result, but one at rest has. For each quality the library says how far off it can be, and more steps
  are always allowed.
- **Real numbers.** A fabric has a mass, a stretch, a shear and a bending in SI units, each with a source, and no knobs from 0 to 1.

## Who does what

| Work | Project |
|---|---|
| Rigid things | [impetus](https://github.com/MacCracken/impetus) |
| What flows: water, sand, snow | [pravash](https://github.com/MacCracken/pravash) |
| How stiff and how strong a material is | [dravya](https://github.com/MacCracken/dravya) |
| **What stays in one piece and gives way** | **tawami** |
| Shapes, and what they look like | [katachi](https://github.com/MacCracken/katachi), [hada](https://github.com/MacCracken/hada) |

## Documents

- [Plan](docs/development/plan.md): scope, design and measurements
- [Roadmap](docs/development/roadmap.md): the phases up to 1.0.0
- [Decisions](docs/adr/README.md) and [notes](docs/architecture/README.md)

## Build

```sh
cyrius deps
cyrius build programs/smoke.cyr build/tawami-smoke
cyrius test
```

## License

GPL-3.0-only, see [LICENSE](LICENSE).
