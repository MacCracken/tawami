# Contributing to tawami

## Setup

```sh
git clone https://github.com/MacCracken/tawami.git
cd tawami
# The toolchain, at the version that cyrius.cyml pins
curl -sSf https://raw.githubusercontent.com/MacCracken/cyrius/main/scripts/install.sh | CYRIUS_VERSION=6.7.24 sh
cyrius deps
cyrius test
```

## Pull requests

1. Fork, and branch from `main`.
2. One logical change per commit.
3. New functions come with tests, and repairs with a test that failed before.
4. Run `cyrius test`, `cyrius fmt --check` and `cyrius lint` on what you changed.
5. Say in the CHANGELOG what changed for users. A change to where a cloth comes to rest is one.

## Rules of the code

- Public names start with `tawami_`, `Tawami` or `TAWAMI_`, internal ones with `_`.
- The same input gives the same bits on every target and with every number of threads: [ADR 0004](docs/adr/0004-same-bits-and-a-stated-mistake.md).
- An expected value in a test comes from a formula, a cited source or the second calculation, never from a run of tawami.
- An operation that can't be done returns an error and changes nothing.

## License

By contributing, you agree that your contributions are licensed under GPL-3.0-only (see [LICENSE](LICENSE)).
