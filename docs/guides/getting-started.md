# Getting started with tawami

This is for whoever works on the library. How a project uses it is in the [README](../../README.md#in-your-project).

## Build

```sh
cyrius deps --features model,wind,stuff                # resolve katachi and hisab, for the second bundle, pavan and dravya
cyrius build programs/smoke.cyr build/tawami-smoke       # compile-link smoke
cyrius distlib --all                                   # produce both bundles in dist/
cyrius test                                            # run tests/*.tcyr
```

## Layout

- `scripts/probes/` — the programs that answered M0's questions. They have manifests of their own and are no part of the library.
- `src/` — the library. `src/lib.cyr` names its modules in the order of `[lib]` in `cyrius.cyml`; the gate checks that the two agree.
- `programs/smoke.cyr` — minimal end-to-end smoke. CI builds this on every push.
- `programs/drape.cyr` — the measured fabrics in a drape tester, beside the real ones ([note 015](../architecture/015-how-far-a-drape-can-be-foretold.md)). Run it by hand after a change of bending, shear or `tawami_rest`; it takes about a minute with eight threads.
- `tests/*.tcyr` — the suites. `tests/tell.cyr` and `tests/shared.cyr` have what they share, `tests/newton.cyr` the second calculation. `told(what, x)` prints a measured number, and the gate
  compares those between the targets. `tests/part.cyr` measures what a cloth has become in a model, and `tests/judge.cyr` judges from outside whether a world is at rest.
- `dist/tawami.cyr` — single-file bundle produced by `cyrius distlib`. Consumers `include` this from their own `cyrius.cyml [deps.tawami] modules = ["dist/tawami.cyr"]`.
- `dist/tawami-model.cyr` — the same, the last calculation, the way into a katachi model, and dravya's numbers. It needs hisab and katachi in front of it. A program takes the one or the other.
- `lib/` — the standard library's modules, katachi with hisab, which only `src/katachi.cyr` and its suites use, pavan for a suite and the flag, and dravya for a suite and the cord of rubber. A suite that needs them includes them by name, so the others compile without them.

## Adding a feature

1. Edit a module in `src/`, or add one to `src/lib.cyr` and to `[lib]` and `[lib.model]` in `cyrius.cyml`. One for models only goes into `src/model.cyr` and `[lib.model]`.
2. Add a test, whose expected value comes from a formula, a cited source or the second calculation. A suite that takes more than about four seconds is cut in two, because the gate runs them once for each target
   and qemu takes ten times as long.
3. For a new public call, write it down in `tests/every.cyr` (`tests/every-model.cyr` when it is for models), with each number that it takes. It is tried then with numbers that it wasn't meant for, and without memory. Who is refused has to leave the world as it was: what makes several
   things notes what there was before (`_tawami_so_far`), and takes back what it has begun (`_tawami_take_back`).
4. `cyrius distlib --all` to regenerate the bundles, and `bash scripts/reference.sh > docs/reference.md` for the page of all calls.
5. `bash scripts/gates.sh`. It has a section for each platform and each kind of check, such as `bash scripts/gates.sh x86_64`; its first lines name them. CI runs each on a machine of its own, and compares what they measured.
6. A CHANGELOG entry.

See [`../adr/template.md`](../adr/template.md) when a non-trivial design choice deserves an ADR.
