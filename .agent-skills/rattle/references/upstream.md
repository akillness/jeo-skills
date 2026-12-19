# Rattle Upstream Reference

- **Repository**: <https://github.com/anthropics/rattle>
- **Pinned Commit**: `3237c1496bb7566637d2bacf51c67d8c984d4e56` (`2026-12-17`)
- **License**: `Apache-2.0` (copyright 2026 Anthropic PBC; third-party notices in `NOTICE`)
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Repository: `git clone https://github.com/anthropics/rattle.git`
- AnTT proof assistant: `cargo build --release -p antt` (from `antt/`); check projects with `antt check src` (or `antt check --allow-holes src/Foo.antt`)
- Rattle compiler bootstrap (x86-64 Linux, AVX2, 32 GiB RAM, 4-6 hours): check for `rattle/build/rattle` first; otherwise `(cd ../antt && rustup target add x86_64-unknown-linux-musl) && ./bootstrap.sh` from `rattle/`
- Bazel verification loop (x86-64 Linux, Bazelisk as `bazel`, gcc, 16+ GiB RAM): `bazel run //tests/programs/cat`, `bazel run //PACKAGE:NAME.dev`, finish with `bazel build` (exit 0)
- `x86-model` (Lean 4 via `elan`): `export ANTT_HOME=/path/to/antt-checkout && ./env.sh ./build_all.sh` (or `lake build` for Lean components alone)

## Key Architecture & Concepts

- **Three Major Artifacts**: `rattle/` (Rust-like dependently-typed language, compiler, program logic, stdlib, verified `exprc`/`zlib`/`ray_tracer` examples), `antt/` (Cartesian cubical type theory proof assistant & Mathlib translation), and `x86-model/` (formal x86-64 & Linux process model in Lean and AnTT with `x86-run` and `x86-examples`).
- **Verification & Threat Model**: Contracts (`requires`/`ensures` in AnTT) lift into proof obligations over MIR; the self-hosted O3 backend proves refinement down to x86 Linux executables, while the source-to-MIR frontend is trusted (see `rattle/docs/THREAT_MODEL.md`).
- **Upstream Agent Guides**: Inside a checkout, `AGENTS.md` routes `.rt`/`specs/`/`proofs/` work to `skills/rattle/SKILL.md` and `.antt` proof-term work to `skills/antt/SKILL.md`.
- **Research-Preview & Sandbox Boundaries**: Unmaintained and not security audited — never deploy to production or verify untrusted/malicious code; `x86-run` executes guest system calls directly on the host (isolate untrusted binaries in a VM).
- **Boundaries**: Route porting codebases to ordinary Rust to `rust-anything`, installing Rust apps to `rustyard`, and general Lean/TLA+/SMT verification workflows outside Rattle/AnTT to `100x-engineer`.
