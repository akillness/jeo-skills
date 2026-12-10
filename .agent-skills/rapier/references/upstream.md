# Upstream Provenance: `dimforge/rapier`

- **Repository**: <https://github.com/dimforge/rapier>
- **Pinned Commit**: `475caa3ff4646fd9a796b67d14116256f4962bc7` (`2026-10-10`)
- **License**: `Apache-2.0`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Rust crates: `rapier2d`, `rapier3d`, `rapier2d-f64`, `rapier3d-f64`
- Source examples: `git clone https://github.com/dimforge/rapier.git && cargo run --release --bin all_examples3`
- Web/WASM bindings: `@dimforge/rapier2d` / `@dimforge/rapier3d` (under `bindings/`)

## Key Architecture & Concepts

- **2D & 3D Deterministic Rust Physics**: Rigid bodies, colliders, multibody/impulse joints, raycasts/shapecasts, character controllers, and optional cross-platform determinism.
- **Multi-Target Integrations**: Native Rust (`bevy_rapier`), Godot plugins, and WebAssembly JS/TS bindings.
- **Boundaries**: Route C++ Jolt Physics to `jolt-physics`, Unity physics to `create-2d-physics` / `fix-3d-physics-collisions`, and simple 2D Canvas Matter.js to `matterjs`; gate builds and installs with user confirmation.
