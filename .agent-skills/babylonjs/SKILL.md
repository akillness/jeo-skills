---
name: babylonjs
description: >
  Operate BabylonJS/Babylon.js (v9.40.0, Apache-2.0), the modular TypeScript 3D web game and rendering
  engine. Use when wiring tree-shakeable ES6 @babylonjs/core, @babylonjs/loaders, @babylonjs/gui,
  @babylonjs/materials, @babylonjs/post-processes, @babylonjs/inspector, and Smart Filters,
  initializing WebGPUEngine.initAsync() with WebGL2 fallback, integrating Havok WASM physics under its
  separate @babylonjs/havok license boundary, or gating external Babylon Playground snippets. Do not mix
  legacy UMD babylonjs with scoped @babylonjs/* packages. Route Three.js scenes to threejs-fundamentals.
  Triggers on: babylonjs, Babylon.js, @babylonjs/core, WebGPUEngine, @babylonjs/inspector, babylon smartFilters.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream BabylonJS/Babylon.js modular ES6 packages require Node.js/npm tooling; WebGPUEngine requires WebGPU browser support.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/BabylonJS/Babylon.js
  upstream_commit: 4da6161ea459fd813a16fb5abd1f38a89e61c02e
  pinned_at: "2026-12-27"
---
# Babylon.js (`BabylonJS/Babylon.js`)

Source-pinned operator guide for `BabylonJS/Babylon.js` (`v9.40.0`, `Apache-2.0`), covering modular ES6 `@babylonjs/*` packages, WebGPU/WebGL2 initialization, `@babylonjs/inspector`, Smart Filters, and optional Havok WASM physics boundaries.

## When to use this skill

- Build, configure, or debug modular TypeScript 3D games and viewers using `@babylonjs/core`, `@babylonjs/loaders`, `@babylonjs/gui`, `@babylonjs/materials`, `@babylonjs/post-processes`, `@babylonjs/inspector`, or Smart Filters.
- Initialize `WebGPUEngine.initAsync()` with a clean WebGL2 `Engine` fallback and manage single-owner resize/render loops plus `scene.dispose()` / `engine.dispose()`.
- Audit package imports to prevent mixing legacy UMD `babylonjs` packages with tree-shakeable scoped `@babylonjs/*` packages.
- **Boundary**: route imperative Three.js scenes to `threejs-fundamentals`, React Three.js component trees to `react-three-fiber`, PlayCanvas engine apps to `playcanvas`, standalone Rust/WASM Rapier physics to `rapier`, and Rust native/WASM ECS games to `bevy`.
- **License**: `Apache-2.0` (`license.md` + `NOTICE.md`) — keep zero upstream source vendored in `jeo-skills`.

## Instructions

1. **Run offline preflight first**: `python3 scripts/preflight.py --json` (pass `--project /abs/path/to/app` to inspect `package.json` declarations safely without running npm, or `--repo /abs/path/to/Babylon.js` to check pinned digests).
2. **Enforce scoped ES6 package consistency**: install and import from aligned `@babylonjs/*` major versions (`@babylonjs/core`, `@babylonjs/loaders`, `@babylonjs/gui`, etc.). Never mix legacy unscoped UMD packages (`babylonjs`, `babylonjs-loaders`) with scoped `@babylonjs/*` imports in the same bundle.
3. **Initialize WebGPU asynchronously with WebGL2 fallback**: check `await WebGPUEngine.IsSupportedAsync`, construct `new WebGPUEngine(canvas)`, and call `await engine.initAsync()` before creating scenes or starting `engine.runRenderLoop(...)`; fall back to `new Engine(canvas, true)` on WebGL2-only environments.
4. **Keep `@babylonjs/inspector` dev-only and Smart Filters bounded**: load `@babylonjs/inspector` via dynamic `import()` behind development guards so production bundles stay lean (upstream develops it under `packages/public/@babylonjs/inspector-v2/`; `@babylonjs/inspector-v2` is not an npm package), and dispose Smart Filter/post-process pipelines alongside their owning scene.
5. **Isolate `@babylonjs/havok` WASM licensing and remote snippets**: `@babylonjs/havok` carries separate Havok WASM binary terms distinct from Babylon.js's `Apache-2.0` core license — review those terms and obtain user confirmation before adding Havok. Treat external Babylon Playground snippets (`snippetServer`) and remote glTF/HDR assets as untrusted code/data; never execute fetched playground scripts without review.
6. **Confirm runtime actions**: gate `npm install`, local dev servers, remote asset/snippet fetches, and Playwright capture runs with explicit user confirmation.

## References

- [references/upstream.md](references/upstream.md) — pinned commit coordinates, `packages/dev/` module map, `WebGPUEngine` & Havok boundaries, and cross-routing table.
- [references/source.json](references/source.json) — audited SHA-256 digests and GitHub blob URLs for selected upstream files.
- [evals/evals.json](evals/evals.json) — authored routing, package-hygiene, and license-boundary scenarios.
- [scripts/preflight.py](scripts/preflight.py) — offline tool-discovery, `package.json` inspection, and selected-file pin checker.
