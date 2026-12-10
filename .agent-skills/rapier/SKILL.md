---
name: rapier
description: >
  Operate dimforge/rapier, Dimforge's Apache-2.0 2D and 3D Rust physics engines (rapier2d, rapier3d, rapier2d-f64, rapier3d-f64) with deterministic simulation, SIMD/parallelism, and integrations for Bevy, Godot, and Web/WASM games. Use when integrating Rapier crates or JS/WASM bindings, tuning fixed-timestep rigid-body/collider/joint pipelines, or running dimforge/rapier examples (cargo run --release --bin all_examples2|all_examples3). Do not use for C++ AAA Jolt physics (route to jolt-physics), Unity physics (route to create-2d-physics or fix-3d-physics-collisions), or lightweight JS-only 2D physics (route to matterjs). Triggers on: rapier, rapier2d, rapier3d, dimforge rapier, rust physics engine, rapier wasm.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream builds with Rust/Cargo (rapier2d/rapier3d) and offers WASM/JS bindings.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/dimforge/rapier
  upstream_commit: 475caa3ff4646fd9a796b67d14116256f4962bc7
  pinned_at: "2026-12-10"
---
# Rapier Physics (`dimforge/rapier`)

Source-pinned operator guide for `dimforge/rapier` (Apache-2.0), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate dimforge/rapier, Dimforge's Apache-2.0 2D and 3D Rust physics engines (rapier2d, rapier3d, rapier2d-f64, rapier3d-f64) with deterministic simulation, SIMD/parallelism, and integrations for Bevy, Godot, and Web/WASM games. Use when integrating Rapier crates or JS/WASM bindings, tuning fixed-timestep rigid-body/collider/joint pipelines, or running dimforge/rapier examples (cargo run --release --bin all_examples2|all_examples3). Do not use for C++ AAA Jolt physics (route to jolt-physics), Unity physics (route to create-2d-physics or fix-3d-physics-collisions), or lightweight JS-only 2D physics (route to matterjs). Triggers on: rapier, rapier2d, rapier3d, dimforge rapier, rust physics engine, rapier wasm.
- Boundary: Gate `cargo add` / `cargo build` / `cargo run` commands and npm WASM package installs with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Check `cargo`, `rustc`, and `git` availability before cloning `dimforge/rapier` or adding `rapier2d`/`rapier3d` crates**
3. **Pick the exact dimensionality and precision crate (`rapier2d`, `rapier3d`, `rapier2d-f64`, `rapier3d-f64`) or official `@dimforge/rapier2d`/`@dimforge/rapier3d` WASM binding**
4. **Run `PhysicsPipeline::step` at a fixed deterministic timestep with explicit collision/contact event collectors and `IslandManager` sleep rules**
5. **Inspect upstream examples on demand: `cargo run --release --bin all_examples2` or `all_examples3`**
6. **Gate `cargo` builds, crate dependency edits, and npm WASM installs with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
