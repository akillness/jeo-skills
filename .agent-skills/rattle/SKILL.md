---
name: rattle
description: >
  Operate anthropics/rattle (Apache-2.0, research preview, not security audited), Anthropic's verified Rust-like dependently-typed systems language (rattle/), Cartesian cubical type theory proof assistant (antt/), and formal x86-64/Linux processor model (x86-model/) with requires/ensures contracts, verified unsafe blocks, and a self-hosted O3 backend. Use when planning x86-64 Linux builds (bootstrap.sh, bazel run //PACKAGE:NAME.dev, bazel build), running AnTT proof checks (cargo build --release -p antt, antt check), or exploring x86-model demos (lake build, x86-run) and upstream skills/rattle and skills/antt guides. Do not use for porting codebases to ordinary Rust (route to rust-anything), installing Rust apps (route to rustyard), or general Lean/TLA+/SMT verification workflows outside Rattle/AnTT (route to 100x-engineer). Triggers on: rattle, anthropics rattle, antt proof assistant, cubical type theory antt, x86-model lean, verified rust-like language.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream Rattle compiler targets x86-64 Linux with AVX2, Bazelisk (bazel), gcc, 16+ GiB RAM (32 GiB RAM and 4-6 hours for ./bootstrap.sh with rustup); AnTT builds with Cargo; x86-model builds with Lean 4 (elan/lake).
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/anthropics/rattle
  upstream_commit: 3237c1496bb7566637d2bacf51c67d8c984d4e56
  pinned_at: "2026-12-19"
---
# Rattle (`anthropics/rattle`)

Source-pinned operator guide for `anthropics/rattle` (`Apache-2.0`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate anthropics/rattle (Apache-2.0, research preview, not security audited), Anthropic's verified Rust-like dependently-typed systems language (rattle/), Cartesian cubical type theory proof assistant (antt/), and formal x86-64/Linux processor model (x86-model/) with requires/ensures contracts, verified unsafe blocks, and a self-hosted O3 backend. Use when planning x86-64 Linux builds (bootstrap.sh, bazel run //PACKAGE:NAME.dev, bazel build), running AnTT proof checks (cargo build --release -p antt, antt check), or exploring x86-model demos (lake build, x86-run) and upstream skills/rattle and skills/antt guides. Do not use for porting codebases to ordinary Rust (route to rust-anything), installing Rust apps (route to rustyard), or general Lean/TLA+/SMT verification workflows outside Rattle/AnTT (route to 100x-engineer). Triggers on: rattle, anthropics rattle, antt proof assistant, cubical type theory antt, x86-model lean, verified rust-like language.
- **License & Boundary**: `Apache-2.0` (copyright 2026 Anthropic PBC; third-party notices in `NOTICE`); keep zero upstream source, proofs, or binaries vendored in `jeo-skills`. Research preview, unmaintained, and **not security audited** — never use for production deployment or verifying untrusted/malicious code; `x86-run` is not a security sandbox (executes guest syscalls on host — run untrusted binaries in a VM).

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Check platform prerequisites and existing build artifacts before bootstrapping: Rattle requires x86-64 Linux with AVX2, Bazelisk (`bazel`), `gcc`, and 16+ GiB RAM; check for an existing `rattle/build/rattle` before running `./bootstrap.sh` (which takes 4-6 hours and 32 GiB RAM)**
3. **Follow upstream `AGENTS.md` routing inside a checkout: read upstream `skills/rattle/SKILL.md` for `.rt` / `specs/` / `proofs/` work and `skills/antt/SKILL.md` for `.antt` definitions and cubical proof terms**
4. **Use the intended proof loop without weakening soundness: iterate with `bazel run //PACKAGE:NAME.dev` and `antt check --allow-holes`, finish with `bazel build` (exit 0) and `antt check src` (use `--no-cache` and `antt print --standalone` for third-party verdicts), and never pass `proved = False`, `unproved`, `axioms`, or `rattle build --unproved` as verified**
5. **Respect the research-preview security boundary: never deploy Rattle to production or verify untrusted/malicious code, and treat `x86-run` as an unsandboxed host-syscall runner (isolate untrusted binaries in a VM)**
6. **Gate repository clones, `rustup target add x86_64-unknown-linux-musl`, multi-hour `./bootstrap.sh` runs, Cargo/Bazel/Lean builds, and `x86-examples` execution with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
