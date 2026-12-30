---
name: three-geospatial
description: >
  Operate takram-design-engineering/three-geospatial (MIT, core@0.9.1), a modular Three.js and
  React Three Fiber monorepo for geospatial rendering with precomputed atmospheric scattering
  (@takram/three-atmosphere), volumetric clouds (@takram/three-clouds), GIS helpers
  (@takram/three-geospatial), and post-processing effects (@takram/three-geospatial-effects).
  Use when pairing atmospheric lighting, clouds, or Earth-scale coordinates with
  3d-tiles-renderer, astronomy-engine, or Three.js/R3F, or evaluating the WebGPU node-based
  rewrite. Do not use for general Three.js fundamentals (threejs-fundamentals), shaders
  (threejs-shaders), R3F orchestration (react-three-fiber), PMTiles archives (pmtiles), or
  Gaussian Splatting (spark). Triggers on: three-geospatial, @takram/three-atmosphere,
  @takram/three-clouds, @takram/three-geospatial, geospatial atmospheric scattering,
  three.js volumetric clouds.
allowed-tools: Read Glob Grep Bash
compatibility: Node.js, npm/pnpm, Three.js >=0.170.0, React >=19.0, @react-three/fiber >=9.0.4, postprocessing >=6.36.4. Preflight runs offline in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/takram-design-engineering/three-geospatial
  upstream_commit: b012ad06d858fc035d88aacfd73f092f93c994e4
  release_tag: "core@0.9.1"
  pinned_at: "2026-12-30"
---
# Three Geospatial (`takram-design-engineering/three-geospatial`)

Source-pinned operator guide for [`takram-design-engineering/three-geospatial`](https://github.com/takram-design-engineering/three-geospatial) (`MIT`, commit `b012ad06d858fc035d88aacfd73f092f93c994e4`, latest tag `core@0.9.1`). Covers the 4 publishable Nx monorepo packages, peer dependency requirements, WebGL vs WebGPU API migration boundaries, and GIS library pairing. Zero upstream source files, shaders, or assets are vendored in `jeo-skills`.

## When to use this skill

- Add physically based precomputed atmospheric scattering (`@takram/three-atmosphere`) or geospatial volumetric clouds (`@takram/three-clouds`) to a Three.js or React Three Fiber scene.
- Use GIS coordinate and rendering helpers from `@takram/three-geospatial` or effects from `@takram/three-geospatial-effects` alongside `3d-tiles-renderer` (`NASA-AMMOS/3DTilesRendererJS`) and `astronomy-engine`.
- Decide between the current shader-chunk WebGL API and the node-based WebGPU rewrite (`@takram/three-atmosphere/webgpu`, `@takram/three-geospatial/webgpu`).
- **Sibling Routing**:
  - Core Three.js scene setup, cameras, and render loops: `threejs-fundamentals`
  - Custom GLSL shader authoring: `threejs-shaders`
  - React Three Fiber component architecture and helpers: `react-three-fiber`
  - Vector/raster PMTiles archives and tile serving: `pmtiles`
  - 3D Gaussian Splatting in the browser: `spark`

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/three-geospatial` (use `/private/tmp` on macOS rather than symlinked `/tmp`) to verify the 8 pinned SHA-256 digests in `references/source.json`. Tool discovery is offline and sets `runtime_verified: false`.

2. **Install only the publishable packages you need**:
   - `@takram/three-atmosphere` (`0.19.1`, Beta) — precomputed atmospheric scattering.
   - `@takram/three-clouds` (`0.7.6`, Beta) — geospatial volumetric clouds.
   - `@takram/three-geospatial` (`0.9.1`, Alpha, in `packages/core`) — fundamental GIS rendering functions.
   - `@takram/three-geospatial-effects` (`0.6.4`, Alpha) — post-processing effects.
   - Packages outside those 4 directories in the upstream repo are example packages and are not intended for production use.

3. **Match exact peer dependencies before installing**:
   - `three >=0.170.0`, `react >=19.0`, `@react-three/fiber >=9.0.4`.
   - `postprocessing >=6.36.7` for atmosphere/clouds (`>=6.36.4` for effects), `@react-three/postprocessing >=3.0.4`.
   - `@react-three/drei >=10.0.2` when using `@takram/three-atmosphere`.

4. **Pick one rendering architecture (do not mix WebGL and WebGPU paths)**:
   - Legacy WebGL path uses shader-chunk-based post-processing.
   - WebGPU path uses a node-based rewrite that is **API-incompatible** with the shader-chunk API:
     - `atmosphere` (`packages/atmosphere/WEBGPU.md`): Done.
     - `core` (`packages/core/WEBGPU.md`): Done.
     - `clouds`: Work in progress.
     - `effects`: planned to be merged with `core`.

5. **Pair with dedicated GIS/ephemeris tooling**:
   - Combine with `NASA-AMMOS/3DTilesRendererJS` (`3d-tiles-renderer`) for 3D Tiles streaming and `astronomy-engine` for sun/moon positioning.
   - Confirm before modifying an existing project's `package.json`, lockfile, or upgrading React/Three major versions.

## Examples

- **Install core + atmosphere + clouds for React Three Fiber**:
  ```bash
  pnpm add @takram/three-geospatial @takram/three-atmosphere @takram/three-clouds \
    three @react-three/fiber @react-three/drei @react-three/postprocessing postprocessing
  ```
- **Verify a local checkout against the pinned manifest**:
  ```bash
  python3 scripts/preflight.py --repo /private/tmp/three-geospatial --json
  ```

## Best practices

- Select only the required `@takram/*` packages rather than expecting an all-in-one Web GIS framework.
- Check WebGPU package status (`atmosphere`/`core` done, `clouds` WIP, `effects` merging into `core`) before starting a WebGPU-first project.
- Keep `three`, `@react-three/fiber`, `react`, and `postprocessing` aligned with each package's declared `peerDependencies`.
- Treat Takram's monorepo apps and storybook directories as reference examples, not production libraries.

## References

- [references/upstream.md](references/upstream.md) — package matrix, versions, peer dependencies, WebGPU migration status, and sibling routing.
- [references/source.json](references/source.json) — pinned commit `b012ad06d858fc035d88aacfd73f092f93c994e4`, `MIT`, and 8 verified SHA-256 digests.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — 4 authored routing, package-selection, peer-dependency, and WebGPU migration eval scenarios.
