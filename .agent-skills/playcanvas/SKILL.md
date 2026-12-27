---
name: playcanvas
description: >
  Operate playcanvas/engine (v2.25.0, MIT), the open-source WebGPU and WebGL2 3D game and graphics
  engine SDK. Use when building or debugging PlayCanvas AppBase/Entity/Component browser games,
  3D Gaussian Splatting (3DGS/.ply/.sog) viewers, glTF asset pipelines, WebXR scenes, or esbuild/Vite
  PlayCanvas bundles with explicit resource disposal and CSP asset provenance gates. Scope strictly to
  the playcanvas engine SDK (separate from PlayCanvas Editor cloud workflows). Route declarative React
  Three.js scenes to react-three-fiber and imperative Three.js to threejs-fundamentals. Triggers on:
  playcanvas, playcanvas/engine, pc.Application, pc.AppBase, PlayCanvas WebGPU, PlayCanvas 3DGS, playcanvas.d.ts.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream playcanvas/engine uses Node.js >=18.3.0 and ES modules; WebGPU requires a supported browser context.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/playcanvas/engine
  upstream_commit: c76b6ff5c608484d46be0047803697ef97634b68
  pinned_at: "2026-12-27"
---
# PlayCanvas Engine (`playcanvas/engine`)

Source-pinned operator guide for `playcanvas/engine` (`v2.25.0`, `MIT`), focused strictly on the open-source WebGPU/WebGL2 engine SDK rather than PlayCanvas Editor cloud workflows.

## When to use this skill

- Build, configure, or debug browser 3D games and viewers using `playcanvas` (`AppBase`, `Application`, `Entity`, Component systems, `createGraphicsDevice`).
- Wire WebGPU with WebGL2 fallback, glTF/GLB asset pipelines, WebXR sessions, or 3D Gaussian Splatting (`.ply` / `.sog`) rendering.
- Set up TypeScript typing (`playcanvas.d.ts`), esbuild/Vite bundling, explicit asset disposal, or CSP provenance rules for PlayCanvas builds.
- **Boundary**: scope strictly to the `playcanvas` npm/engine SDK — exclude hosted PlayCanvas Editor projects and cloud publishing services. Route React component-tree Three.js scenes to `react-three-fiber`, imperative Three.js to `threejs-fundamentals`, modular Babylon.js apps to `babylonjs`, and Rust native/WASM games to `bevy`.
- **License**: `MIT` — keep zero upstream source vendored in `jeo-skills`.

## Instructions

1. **Run offline preflight first**: `python3 scripts/preflight.py --json` (pass `--project /abs/path/to/app` to inspect `package.json` safely without executing Node/npm, or `--repo /abs/path/to/engine` to verify pinned upstream digests).
2. **Select the backend explicitly before scene setup**: use `createGraphicsDevice(canvas, { deviceTypes: ['webgpu', 'webgl2'] })` for WebGPU-first initialization with graceful WebGL2 fallback. For `AppBase`, construct `new AppBase(canvas)` and pass the device via `app.init({ graphicsDevice, ... })` (whereas `new Application(canvas, { graphicsDevice })` accepts options directly). Confirm browser WebGPU support before enabling WebGPU-only compute/shader features.
3. **Structure scenes around one `AppBase`/`Entity`/Component owner**: attach scripts/components deterministically, register only the component systems your app needs when using tree-shaken `AppBase`, and keep a single resize observer calling `app.resizeCanvas()`.
4. **Gate 3DGS (`.ply`/`.sog`) and `.glb` asset provenance, size, and CSP**: treat third-party Gaussian splats and glTF files as untrusted binary inputs. Enforce explicit byte-size caps, allowlisted origins (prefer self-hosted local assets under strict `connect-src`/`img-src` CSP), and confirm user approval before downloading remote splat datasets or starting local dev servers.
5. **Enforce deterministic teardown and GPU disposal**: call `asset.unload()`, destroy dynamically created entities/textures/render targets, and call `app.destroy()` on route unmount or test cleanup to prevent WebGL/WebGPU context leaks.
6. **Confirm installs and runtime actions**: gate `npm install playcanvas`, local preview servers, headless browser captures, and upstream repo clones with explicit user confirmation.

## References

- [references/upstream.md](references/upstream.md) — pinned commit coordinates, `v2.25.0` details, backend/architecture matrix, security/CSP guardrails, and cross-routing table.
- [references/source.json](references/source.json) — audited SHA-256 digests and GitHub blob URLs for selected upstream files.
- [evals/evals.json](evals/evals.json) — authored routing, CSP, and lifecycle scenarios (not executed runtime benchmarks).
- [scripts/preflight.py](scripts/preflight.py) — offline tool-discovery, `package.json` inspection, and selected-file pin checker.
