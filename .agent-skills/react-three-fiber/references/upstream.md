# React Three Fiber — Pinned Upstream Evidence

- **Repository**: <https://github.com/pmndrs/react-three-fiber>
- **Default branch**: `master`
- **Pinned commit**: `d23a8b4b6415ba8df3516a37d379c076c5343e28` (committed `2026-12-03`)
- **Inspected package**: `@react-three/fiber` `v9.8.1`
- **License (SPDX)**: `MIT` (verified in root `LICENSE` and `packages/fiber/package.json`)

## React / Three.js Version Matrix

| `@react-three/fiber` | React / React DOM | `three` | Notes |
|----------------------|-------------------|---------|-------|
| **`v9.8.1` (current pinned)** | `>=19 <19.4` | `>=0.156` | React 19 reconciler; default for new React 19 apps. |
| **`v8.x` (legacy branch)** | `>=18 <19` | `>=0.155` | Use for React 18 apps and older ecosystem addons such as `@theatre/r3f` (`^8.13.6`). |

## Ecosystem Pointers (Install Only When Requested)

- `@react-three/drei` (`pmndrs/drei` @ `cde4f6aedb2a8a2cc22ea6b6b5209ce4dca3d823`, `v10.7.9`, `MIT`) — common helpers (controls, environment, `<Html>`, loaders, instancing); see [`drei-helpers.md`](drei-helpers.md) including the `<Environment preset="...">` remote CDN/CSP warning.
- `@react-three/postprocessing` — declarative wrapper over `pmndrs/postprocessing` (`Zlib`); see [`../../threejs-postprocessing/references/pmndrs-postprocessing.md`](../../threejs-postprocessing/references/pmndrs-postprocessing.md).
- `@react-three/rapier` — WASM 3D physics integration (see catalog `rapier` for Rust/WASM engine details).

## Choosing Between `react-three-fiber`, `threejs-fundamentals`, and Other Skills

| Need | Route to |
|------|----------|
| Declarative React component-tree 3D scene (`<Canvas>`, `useFrame`, `useThree`) | **`react-three-fiber`** |
| Framework-agnostic imperative Three.js (`WebGLRenderer`, custom RAF loop, vanilla JS/TS) | `threejs-fundamentals` (and `threejs-*` family) |
| High-throughput 2D WebGL/WebGPU sprites, filters, or particle scenes | `pixijs` |
| Visual keyframe timeline editor / JSON-exported choreography | `theatre-js` |
| Measured frame drops, offscreen CPU cost, or GPU leak audits | `optimize-web-animations` / `game-perf` |

## Safety & Performance Checklist

1. Clamp `dpr={[1, 2]}` on `<Canvas>`.
2. Avoid React `setState` and `new THREE.*()` allocations inside `useFrame`.
3. Use `frameloop="demand"` + `invalidate()` for static/product viewers.
4. Keep `dispose={null}` strictly for shared resources with a single explicit owner.
5. Respect `prefers-reduced-motion: reduce` for continuous ambient motion.
