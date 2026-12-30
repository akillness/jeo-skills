---
name: spark
description: >
  Operate sparkjsdev/spark (v2.5.0, MIT), World Labs' 3D Gaussian Splatting renderer for
  Three.js targeting WebGL2 browsers. Use when loading or rendering .PLY, .SPZ (including v4
  streaming ZSTD via zrip), .SPLAT, .KSPLAT, or .SOG (v3) splats with SparkRenderer and
  SplatMesh, editing splats dynamically via dyno GPU shader graphs or SplatEditSdf, tuning
  sortPrecision or trimAccumulators VRAM, or building the Rust/WASM spark-rs and build-lod
  workspace. Do not use for standard polygon Three.js scenes (threejs-fundamentals), geospatial
  atmosphere/clouds (three-geospatial), code-built Three.js showcase websites (open-3d-skills),
  or mesh cleanup/repair (meshlab). Triggers on: sparkjsdev/spark, @sparkjsdev/spark,
  SparkRenderer, SplatMesh, 3D Gaussian Splatting Three.js, SPZ v4, SOG v3, dyno splat shader.
allowed-tools: Read Glob Grep Bash
compatibility: Node.js, npm, Three.js >=0.180.0, WebGL2 browser. Optional Rust/Cargo toolchain for rust/ build:wasm and build-lod. Preflight runs offline in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/sparkjsdev/spark
  upstream_commit: 6af54f082c6d11a39418e6ca50a17bccb45170c6
  release_tag: "v2.5.0"
  pinned_at: "2026-12-30"
---
# Spark (`sparkjsdev/spark`)

Source-pinned operator guide for [`sparkjsdev/spark`](https://github.com/sparkjsdev/spark) release `v2.5.0` (commit `6af54f082c6d11a39418e6ca50a17bccb45170c6`, `MIT`). Built by World Labs, `@sparkjsdev/spark` integrates 3D Gaussian Splatting directly into the Three.js WebGL2 pipeline alongside regular meshes. Zero upstream source files, binaries, WASM bundles, or splat assets are vendored in `jeo-skills`.

## When to use this skill

- Render 3D Gaussian Splatting scenes in Three.js (`three >=0.180.0`) across WebGL2 browsers, including multiple sorted splat objects, simultaneous viewpoints, and fused mesh/splat scenes.
- Load and transcode major splat formats: `.PLY` (including compressed PLY), `.SPZ` (v4 streaming ZSTD decode via `zrip`), `.SPLAT`, `.KSPLAT`, and `.SOG` (including v3).
- Dynamically animate, displace, recolor, or procedurally synthesize splats using `dyno` GPU shader graphs, `SplatEdit` / `SplatEditSdf`, `SparkPortals`, or `SparkXr`.
- Tune performance and VRAM with `v2.5.0` controls (`sortPrecision` float16 sorting, `trimAccumulators`) or build LOD artifacts via the Rust/WASM workspace (`rust/Cargo.toml`).
- **Sibling Routing**:
  - Standard polygon Three.js scenes and cameras: `threejs-fundamentals`
  - Geospatial atmospheric scattering and volumetric clouds: `three-geospatial`
  - Code-built Three.js showcase websites and 60 fps recording: `open-3d-skills`
  - Triangular mesh repair, decimation, and Poisson reconstruction: `meshlab`

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/spark` (on macOS use `/private/tmp`) to verify the 7 pinned SHA-256 digests in `references/source.json`. Tool discovery is offline and sets `runtime_verified: false`.

2. **Install and initialize in Three.js (`three >=0.180.0`)**:
   - Install `@sparkjsdev/spark` (`2.5.0`) with `three >=0.180.0`.
   - Add a `SparkRenderer({ renderer })` to the `THREE.Scene`, then attach one or more `SplatMesh({ url })` instances.
   - Use exported primitives from `src/index.ts`: `SparkRenderer`, `SplatMesh`, `SplatLoader`, `getSplatFileType`, `PackedSplats`, `ExtSplats`, `PagedSplats`, `SplatPager`, `SplatAccumulator`, `SplatGenerator`, `SplatModifier`, `SplatTransformer`, `Readback`, `transcodeSpz`, `writeSpz`, and `dyno`.

3. **Optimize formats, sorting, and VRAM (`v2.5.0`)**:
   - Prefer `.SPZ` v4 (streams as bytes arrive via `zrip`, cutting peak memory and load time) or `.SOG` v3 for web delivery.
   - Reuse shared `SplatEditSdf` textures across `SplatMesh` instances (packed once per frame in `v2.5.0`).
   - Use `sortPrecision` (default `32`; float16 option for faster CPU sorting) and call `trimAccumulators` to reclaim VRAM from oversized `SplatAccumulator` buffers.

4. **Build, test, or run Rust/WASM tooling from source (optional)**:
   - JS/TS: `npm run build`, `npm run test` (Vitest unit tests), `npm run test:browser` (Playwright), `npm run types`, `npm run lint` (Biome).
   - Rust/WASM: `npm run build:wasm` (`node rust/build_wasm.js`), `npm run build-lod` (`cargo run --manifest-path rust/build-lod/Cargo.toml --release --`), `npm run test:rust`, `npm run lint:rust`.

5. **Confirm before downloading remote splat assets or installing browsers**:
   - `npm run assets:download` fetches external sample assets and Playwright browser tests download browser binaries; ask before invoking them.

## Examples

- **Minimal Three.js + Spark setup**:
  ```js
  import * as THREE from "three";
  import { SparkRenderer, SplatMesh } from "@sparkjsdev/spark";

  const scene = new THREE.Scene();
  const renderer = new THREE.WebGLRenderer();
  scene.add(new SparkRenderer({ renderer }));
  const splat = new SplatMesh({ url: "./scene.spz" });
  scene.add(splat);
  ```
- **Run unit and Rust workspace checks**:
  ```bash
  npm run test
  npm run test:rust
  ```

## Best practices

- Verify `three` meets the `>=0.180.0` peer dependency before mixing Spark with other Three.js addons or R3F ecosystems.
- Use streaming `.SPZ` v4 or `.SOG` v3 instead of raw uncompressed `.PLY` for large browser scenes.
- Call `trimAccumulators` after tearing down or shrinking large dynamic splat scenes to avoid retaining peak VRAM.
- Test WebGL2 fallback and sorting artifacts if switching `sortPrecision` from `32` to float16.

## References

- [references/upstream.md](references/upstream.md) — format matrix, `v2.5.0` exports and changes, npm/Rust scripts, and sibling routing.
- [references/source.json](references/source.json) — pinned `v2.5.0` commit `6af54f082c6d11a39418e6ca50a17bccb45170c6`, `MIT`, and 7 verified SHA-256 digests.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — 4 authored format, `v2.5.0` tuning, Rust/WASM, and sibling-routing eval scenarios.
