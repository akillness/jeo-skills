# Babylon.js — Pinned Upstream Evidence

- **Repository**: <https://github.com/BabylonJS/Babylon.js>
- **Default branch**: `master`
- **Pinned commit**: `4da6161ea459fd813a16fb5abd1f38a89e61c02e`
- **Latest release at pin time**: `9.40.0` (published `2026-12-14`; note older non-semver/legacy tags such as `v4.0.0` appear in tag listings — rely on GitHub Release `9.40.0` or the commit SHA)
- **License (SPDX)**: `Apache-2.0` (verified in `license.md` and `NOTICE.md`)

## Modular `packages/dev/` Surface

Inspected workspace packages under `packages/dev/`: `addons`, `buildTools`, `core`, `gui`, `inspector`, `inspector-v2`, `loaders`, `materials`, `postProcesses`, `proceduralTextures`, `serializers`, `sharedUiComponents`, `smartFilterBlocks`, `smartFilters`.

- Use scoped ES6 packages (`@babylonjs/core`, `@babylonjs/loaders`, `@babylonjs/gui`, `@babylonjs/materials`, `@babylonjs/post-processes`, `@babylonjs/inspector`, Smart Filters) at matching versions. Note that on npm the inspector package is **`@babylonjs/inspector`** (built from the upstream monorepo directory `packages/public/@babylonjs/inspector-v2/`); `@babylonjs/inspector-v2` does not exist on npm, and `@babylonjs/inspector-legacy` is the private old inspector.
- Do not mix legacy UMD `babylonjs` packages with scoped `@babylonjs/*` packages — duplicate engine instances break `instanceof` checks and inflate bundle size.
- Initialize WebGPU asynchronously via `await engine.initAsync()` after checking `await WebGPUEngine.IsSupportedAsync`, with a WebGL2 `Engine` fallback.

## License & Security Boundaries

1. **Optional `@babylonjs/havok` WASM physics**: distributed outside the main `BabylonJS/Babylon.js` `Apache-2.0` source tree; the npm wrapper is MIT while the bundled Havok WASM binary carries separate proprietary/Microsoft-Havok license terms. Review before shipping commercially and never bundle Havok automatically.
2. **External Babylon Playground snippets**: treat remote Playground snippet IDs and external `.glb`/HDR URLs as untrusted code/data; never fetch or execute remote snippets in production or agent sessions without explicit review and user approval.
3. **Approval gates**: confirm `npm install`, local dev servers, remote asset downloads, and Playwright browser captures before execution.

## Cross-Routing

| Need | Route to |
|------|----------|
| Modular `@babylonjs/*`, `WebGPUEngine`, `@babylonjs/inspector`, Smart Filters | **`babylonjs`** |
| PlayCanvas engine SDK (`AppBase`, WebGPU/WebGL2, 3DGS) | `playcanvas` |
| Imperative Three.js scenes | `threejs-fundamentals` |
| React component-tree Three.js scenes | `react-three-fiber` |
| Standalone Rust/WASM 2D/3D physics | `rapier` |
| Automated Chromium playtesting | `playwright` |
