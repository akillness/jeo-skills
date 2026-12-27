# Bevy — Pinned Upstream Evidence

- **Repository**: <https://github.com/bevyengine/bevy>
- **Default branch**: `main`
- **Pinned commit**: `58afec7ae93e6e62f3ab800e1e5ce98e77446655`
- **Latest release at pin time**: `v0.20.1` (published `2026-10-28`, `rust-version = "1.97.1"`); `main` `Cargo.toml` declares `version = "0.20.0-dev"`, `edition = "2024"`, `rust-version = "1.101.0"`
- **License (SPDX)**: **`MIT OR Apache-2.0`** (authoritative in `Cargo.toml`, `LICENSE-MIT`, and `LICENSE-APACHE`; note GitHub's license API surfaces only `Apache-2.0` when two license files exist at root — never describe Bevy as Apache-2.0-only)

## Key Build & Integration Guidance

- **Development iteration**: use `cargo run --features bevy/dynamic_linking` strictly in dev workflows (never enable in release/shipping builds), combined with `[profile.dev.package."*"] opt-level = 3` and `lld`/`mold` linkers when available.
- **Physics boundary**: pair with `bevy_rapier2d` / `bevy_rapier3d` (see [`rapier`](../../rapier/SKILL.md) for `dimforge/rapier` solver/determinism internals) or Avian; match Bevy minor version (`0.20`) before installing plugin crates.
- **Web/WASM builds**: verify `wasm32-unknown-unknown` target, `wasm-bindgen`, and WebGPU vs WebGL2 feature flags before compiling.

## Supply-Chain & Security Gates

1. **Cargo `proc-macro` and `build.rs` compile-time execution**: Cargo executes build scripts and procedural macros on the host during compilation; confirm user approval before running `cargo check`, `cargo build`, `cargo run`, or adding unreviewed third-party crates.
2. **System dependencies**: do not invoke OS package managers (`apt`, `brew`, etc.) silently; list missing audio/windowing libraries and ask first.
3. **External assets**: treat downloaded `.glb`, textures, shaders, and fonts as untrusted inputs with explicit license verification.

## Cross-Routing

| Need | Route to |
|------|----------|
| Bevy ECS (`App`, `Plugin`, `Schedule`, `States`), Bevy `0.20`, `dynamic_linking` | **`bevy`** |
| Standalone `dimforge/rapier` physics engine & determinism | `rapier` |
| Pure-Rust headless B-rep/polyhedral CAD modeling | `sculta` |
| Godot 4 engine (`.tscn`/GDScript) | `godot` |
| Browser 3D engines (`three.js`, PlayCanvas, Babylon.js) | `threejs-fundamentals` / `playcanvas` / `babylonjs` |
