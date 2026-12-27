---
name: bevy
description: >
  Operate bevyengine/bevy (v0.20.1 MSRV 1.97.1 / main 0.20.0-dev MSRV 1.101.0, dual-licensed MIT OR Apache-2.0;
  Rust edition 2024), the data-driven Rust ECS 2D/3D game engine. Use when structuring Bevy App, Plugin,
  Schedule, Query, SystemSet, States, 3D PBR/WebGPU/WASM builds, Bevy 0.20 migration fixes, or fast
  dev iteration with dynamic_linking (development-only, never release builds) and lld/mold linkers,
  while gating Cargo proc-macro and build.rs compile-time execution. Route standalone Rapier crate
  physics details to rapier and Godot projects to godot. Triggers on: bevy, bevyengine, bevy ecs,
  bevy 0.20, bevy dynamic_linking, bevy_rapier, rust bevy game.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream release v0.20.1 requires Rust edition 2024 and MSRV 1.97.1 (main 0.20.0-dev requires MSRV 1.101.0; plus OS window/audio libs on Linux).
license: MIT OR Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/bevyengine/bevy
  upstream_commit: 58afec7ae93e6e62f3ab800e1e5ce98e77446655
  pinned_at: "2026-12-27"
---
# Bevy (`bevyengine/bevy`)

Source-pinned operator guide for `bevyengine/bevy` (`v0.20.1` release MSRV `1.97.1` / `main` `0.20.0-dev` MSRV `1.101.0`, dual-licensed `MIT OR Apache-2.0`, Rust `edition = "2024"`).

## When to use this skill

- Design, scaffold, or debug Bevy ECS game architecture (`App`, `Plugin`, `Schedule`, `Query`, `Commands`, `Resource`, `SystemSet`, `States`).
- Configure fast local iteration (`dynamic_linking` dev-only feature, `[profile.dev.package."*"] opt-level = 3`, `lld`/`mold` linkers) or target native desktop / WebGPU / WASM builds.
- Diagnose Bevy `0.20` API migration issues, Rust `edition = "2024"` / MSRV (`1.97.1` on `v0.20.1`, `1.101.0` on `main`) toolchain mismatches, or physics integration boundaries (`bevy_rapier` / Avian).
- **Boundary**: route standalone `dimforge/rapier` crate internals to `rapier`, pure-Rust headless CAD modeling to `sculta`, Godot 4 projects to `godot`, and Unity/Unreal MCP editor control to `unity-mcp` / `unreal-engine-skills`.
- **License**: **`MIT OR Apache-2.0`** dual license (authoritative `Cargo.toml` + `LICENSE-MIT` + `LICENSE-APACHE`; note GitHub API displays only `Apache-2.0`). Zero upstream source vendored in `jeo-skills`.

## Instructions

1. **Run offline preflight first**: `python3 scripts/preflight.py --json` (pass `--repo /abs/path/to/bevy` to verify selected pinned file digests; no `cargo`/`rustc` subprocesses are executed).
2. **Confirm Rust toolchain & release/dev pin**: verify Rust `edition = "2024"` with MSRV `>= 1.97.1` for release `v0.20.1` or `>= 1.101.0` for `main` (`0.20.0-dev`). Distinguish stable release `v0.20.1` from `main` before writing crate version specs or migration fixes.
3. **Keep `dynamic_linking` strictly development-only**: pass `cargo run --features bevy/dynamic_linking` during local iteration, pair with `[profile.dev.package."*"] opt-level = 3` and `lld`/`mold`, and **never** enable `dynamic_linking` in release or distribution builds (it breaks standalone shipping binaries and increases bundle footprint).
4. **Gate Cargo `proc-macro` and `build.rs` compile-time execution**: Cargo builds run arbitrary host code via procedural macros and build scripts. Review untrusted third-party crates, lockfiles, and `Cargo.toml` feature flags before approving `cargo check`, `cargo build`, `cargo run`, or `cargo add`.
5. **Structure ECS deterministically**: isolate subsystems inside focused `Plugin` modules, separate simulation (`FixedUpdate`) from presentation (`Update`), order conflicting systems explicitly with `SystemSet` / `.chain()`, and gate physics crates (`bevy_rapier3d`/`bevy_rapier2d` vs Avian) through `rapier` when low-level solver configuration is needed.
6. **Confirm OS dependencies and builds**: on Linux, remind the user about required ALSA/udev/X11/Wayland headers without auto-running package managers; gate WASM target installs (`wasm32-unknown-unknown`) and builds with user confirmation.

## References

- [references/upstream.md](references/upstream.md) — pinned commit coordinates, dual-license verification note (`MIT OR Apache-2.0`), MSRV/dev-linking guidance, supply-chain gates, and cross-routing table.
- [references/source.json](references/source.json) — audited SHA-256 digests and GitHub blob URLs for selected upstream files.
- [evals/evals.json](evals/evals.json) — authored routing, dual-license, `dynamic_linking`, and Cargo safety scenarios.
- [scripts/preflight.py](scripts/preflight.py) — offline tool-discovery and selected-file pin checker.
