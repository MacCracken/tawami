# Getting started with tawami

## Build

```sh
cyrius deps                                            # resolve sibling deps
cyrius build programs/smoke.cyr build/tawami-smoke       # compile-link smoke
cyrius distlib                                         # produce dist/tawami.cyr
cyrius test                                            # run tests/*.tcyr
```

## Layout

- `scripts/probes/` — the programs that answered M0's questions. They have manifests of their own and are no part of the library.
- `src/` — the library. `src/lib.cyr` names its modules in the order of `[lib]` in `cyrius.cyml`; the gate checks that the two agree.
- `programs/smoke.cyr` — minimal end-to-end smoke. CI builds this on every push.
- `tests/*.tcyr` — the suites. `tests/tell.cyr` and `tests/shared.cyr` have what they share, `tests/newton.cyr` the second calculation. `told(what, x)` prints a measured number, and the gate
  compares those between the targets.
- `dist/tawami.cyr` — single-file bundle produced by `cyrius distlib`. Consumers `include` this from their own `cyrius.cyml [deps.tawami] modules = ["dist/tawami.cyr"]`.

## Adding a feature

1. Edit a module in `src/`, or add one to `src/lib.cyr` and to `[lib]` in `cyrius.cyml`.
2. Add a test, whose expected value comes from a formula, a cited source or the second calculation.
3. `cyrius distlib` to regenerate the bundle.
4. `bash scripts/gates.sh`.
5. A CHANGELOG entry.

See [`../adr/template.md`](../adr/template.md) when a non-trivial design choice deserves an ADR.
