# tawami — Claude Code Instructions

> **Core rule**: this file is **preferences, process, and procedures** —
> durable rules that change rarely. Volatile state (current version,
> module line counts, supported backends, test counts, dep-gap status,
> consumers) lives in [`docs/development/state.md`](docs/development/state.md).
> Do not inline state here.

## Project Identity

**tawami** (撓み, Japanese: how far something gives way under a load) — cloth, rope, soft solids, sand and hair in motion

- **Type**: Library
- **License**: GPL-3.0-only
- **Language**: Cyrius (toolchain pinned in `cyrius.cyml [package].cyrius`)
- **Version**: `VERSION` at the project root is the source of truth — do not inline the number here
- **Standards**: [First-Party Standards](https://github.com/MacCracken/agnosticos/blob/main/docs/development/first-party/first-party-standards.md) · [First-Party Documentation](https://github.com/MacCracken/agnosticos/blob/main/docs/development/first-party/first-party-documentation.md)

## Goal

Own the motion of things that stay in one piece and give way, for AGNOS: cloth, rope, soft solids, dents and tears;
and of grains, for games. Rigid bodies belong to impetus, what flows to pravash, the laws and numbers of materials to dravya, shapes to katachi, drawing to soorat.

## Current State

> Volatile state lives in [`docs/development/state.md`](docs/development/state.md) —
> current version, surface area, in-flight work, consumers, dep gaps.
> Refreshed every release.

This file (`CLAUDE.md`) is durable rules.

## Scaffolding

Project was scaffolded with `cyrius init` (greenfield) or `cyrius port` (Rust → Cyrius migration). **Do not manually create project structure** — use the tools. If a tool is missing something, fix the tool.

## Quick Start

```sh
cyrius deps                          # resolve sibling deps
cyrius build programs/smoke.cyr build/tawami-smoke
cyrius test                          # run [test] files + tests/*.tcyr
bash scripts/gates.sh                # everything CI runs, on three targets
cyrius distlib --all                 # refresh both bundles in dist/ after a change in src/
```

## Key Principles

- **Correctness over cleverness** — if it's wrong, the bugs own you
- Test after every change, not after the feature is "done"
- ONE change at a time — never bundle unrelated changes
- Research before implementation — check vidya / existing patterns
- Build with `cyrius build`, not raw `cat file | cycc` — the manifest auto-resolves deps and prepends includes
- Source files only need project includes — stdlib / external deps auto-resolve from `cyrius.cyml`
- **The same input gives the same bits on every target and with every number of threads** — only + − × ÷ and √ in the inner loop, and only ganita's `_cr` functions outside it ([ADR 0004](docs/adr/0004-same-bits-and-a-stated-mistake.md), [note 003](docs/architecture/003-same-bits-for-free.md))
- **Every quality has a stated mistake**, with the distance of the points it was measured at. A finer cloth needs more steps ([note 001](docs/architecture/001-finer-needs-more-steps.md))
- **Expected values come from a formula, a cited source or the second calculation**, never from a run of tawami
- **Contact adds no speed** ([note 002](docs/architecture/002-contact-adds-no-speed.md))
- Every buffer declaration is a contract: `var buf[N]` = N **bytes**, not N entries
- `&&` / `||` short-circuit; mixed expressions require explicit parens

## Rules (Hard Constraints)

- **Do not commit or push** — the user handles all git operations
- **Never use `gh` CLI** — use `curl` to the GitHub API if needed
- Do not skip tests before claiming changes work
- Do not use `sys_system()` with unsanitized input — command injection
- Do not trust external data (file / network / args) without validation
- Do not modify `lib/` files (vendored stdlib / dep symlinks)
- Do not hardcode toolchain versions in CI YAML — `cyrius = "X.Y.Z"` in `cyrius.cyml` is the source of truth

## Documentation

- [`docs/adr/`](docs/adr/) — Architecture Decision Records (*why X over Y?*)
- [`docs/architecture/`](docs/architecture/) — Non-obvious constraints (*what's true about the code?*)
- [`docs/guides/`](docs/guides/) — Task-oriented how-tos
- [`docs/examples/`](docs/examples/) — Runnable examples
- [`docs/development/state.md`](docs/development/state.md) — Live state snapshot
- [`docs/development/plan.md`](docs/development/plan.md) — Scope, design and measurements
- [`docs/development/roadmap.md`](docs/development/roadmap.md) — Phases through v1.0
- [`docs/sources.md`](docs/sources.md) — Where the methods come from

## Process

1. **Work phase** — features, roadmap items, bug fixes
2. **Build check** — `cyrius build`
3. **Test + benchmark additions** for new code
4. **Internal review** — performance, memory, correctness, edge cases
5. **Documentation** — update CHANGELOG, `docs/development/state.md`, any ADR the change earned
6. **Version sync** — `VERSION`, `cyrius.cyml`, CHANGELOG header

