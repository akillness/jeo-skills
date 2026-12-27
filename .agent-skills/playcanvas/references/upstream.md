# PlayCanvas Engine — Pinned Upstream Evidence

- **Repository**: <https://github.com/playcanvas/engine>
- **Default branch**: `main`
- **Pinned commit**: `c76b6ff5c608484d46be0047803697ef97634b68`
- **Latest release at pin time**: `v2.25.0` (published `2026-12-17`; note stray/beta tags such as `v.147.1` and `v2.26.0-beta.5` exist — pin to release `v2.25.0` or the commit SHA)
- **License (SPDX)**: `MIT` (verified in root `LICENSE`)
- **Runtime**: Node.js `>=18.3.0` for build/tooling, ES Modules (ES2022), bundled TypeScript definitions (`playcanvas.d.ts`)

## Upstream Build & Architecture Notes

- **Engine SDK only**: this skill covers `playcanvas/engine` (`npm` package `playcanvas`), separate from PlayCanvas Editor cloud projects, REST APIs, and hosted publishing services.
- **Graphics backends**: WebGPU and WebGL2 via `createGraphicsDevice`; `AppBase` lets production apps register only required component systems for smaller bundles, while `Application` provides the full standard set.
- **Key capabilities**: Entity-Component architecture, glTF/GLB loaders, WebXR, physically based materials, clustered lighting, and 3D Gaussian Splatting (`.ply` / `.sog` / `gsplat` component).
- **Upstream docs for agents**: pinned repo includes `AGENTS.md`, `CLAUDE.md`, `context7.json`, `playcanvas.d.ts`, and `examples/`.

## Security & Supply-Chain Guardrails

1. **External 3DGS / `.ply` / `.sog` / `.glb` asset provenance**: validate asset origin, license, and file size before loading; avoid pointing browsers at arbitrary user-supplied remote URLs without an allowlist and CSP (`connect-src`).
2. **Untrusted shader/script inputs**: never `eval` downloaded script assets or attach remote PlayCanvas Editor scripts without reviewing source code.
3. **Approval gates**: confirm `npm install`, dev server startup, remote asset downloads, and Playwright/browser playtest launches with the user before running.

## Cross-Routing

| Need | Route to |
|------|----------|
| PlayCanvas engine SDK (`AppBase`, `Entity`, WebGPU/WebGL2, 3DGS) | **`playcanvas`** |
| Modular TypeScript 3D engine (`@babylonjs/*`, Smart Filters, Havok) | `babylonjs` |
| Imperative Three.js scenes or `threejs-*` rendering topics | `threejs-fundamentals` |
| Declarative React component-tree Three.js scenes | `react-three-fiber` |
| Rust native/WASM ECS 2D/3D engine | `bevy` |
| Automated Chromium playtesting of canvas apps | `playwright` |
