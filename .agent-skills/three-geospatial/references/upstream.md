# Upstream Provenance: `takram-design-engineering/three-geospatial`

- **Repository**: <https://github.com/takram-design-engineering/three-geospatial>
- **Homepage / Storybook**: <https://takram-design-engineering.github.io/three-geospatial>
- **WebGPU Storybook**: <https://takram-design-engineering.github.io/three-geospatial-webgpu>
- **Branch**: `main`
- **Pinned Commit**: `b012ad06d858fc035d88aacfd73f092f93c994e4` (`2026-05-27T06:39:59Z`)
- **Latest Release Tag**: `core@0.9.1`
- **Pinned At**: `2026-12-30`
- **Verified License**: `MIT` (`LICENSE`)

## Publishable Packages (Nx Monorepo)

| Directory | NPM Package | Version | Status | WebGPU Status |
|---|---|---|---|---|
| `packages/atmosphere` | `@takram/three-atmosphere` | `0.19.1` | Beta | Done (`WEBGPU.md`) |
| `packages/clouds` | `@takram/three-clouds` | `0.7.6` | Beta | Work in progress |
| `packages/core` | `@takram/three-geospatial` | `0.9.1` | Alpha | Done (`WEBGPU.md`) |
| `packages/effects` | `@takram/three-geospatial-effects` | `0.6.4` | Alpha | To be merged with `core` |

Other directories (`apps/`, `examples/`, `storybook/`, `storybook-webgpu/`) are example/showcase packages, not production libraries.

## Peer Dependencies

- `packages/core`: `three >=0.170.0`, `react >=19.0`, `@react-three/fiber >=9.0.4`
- `packages/atmosphere`: above plus `@react-three/drei >=10.0.2`, `postprocessing >=6.36.7`, `@react-three/postprocessing >=3.0.4`
- `packages/clouds`: `three >=0.170.0`, `react >=19.0`, `@react-three/fiber >=9.0.4`, `postprocessing >=6.36.7`, `@react-three/postprocessing >=3.0.4`
- `packages/effects`: `three >=0.170.0`, `react >=19.0`, `@react-three/fiber >=9.0.4`, `postprocessing >=6.36.4`, `@react-three/postprocessing >=3.0.4`

## API & Project Context

- Originally created as a rendering prototype for Eukarya's Web GIS engine under Japan's Cabinet Office SBIR program; Takram's commissioned contribution concluded in March 2025.
- Designed to compose with `NASA-AMMOS/3DTilesRendererJS` (`3d-tiles-renderer`) and `astronomy-engine`.
- WebGPU support is a full node-based rewrite replacing the shader-chunk post-processing architecture; the two APIs are incompatible.

## Security Audit Notes

- Read-only inspection via GitHub API at pinned commit `b012ad06d858fc035d88aacfd73f092f93c994e4`.
- Zero upstream source code, binaries, or images vendored into `jeo-skills`; zero remote pipe-to-shell installers documented.

## Sibling Routing

- Core Three.js scene/camera/renderer -> `threejs-fundamentals`
- Custom GLSL shader authoring -> `threejs-shaders`
- React Three Fiber scene composition -> `react-three-fiber`
- PMTiles vector/raster map archives -> `pmtiles`
- 3D Gaussian Splatting -> `spark`
