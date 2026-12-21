# PixiJS — Pinned Upstream Evidence

- **Repository**: <https://github.com/pixijs/pixijs>
- **Default branch**: `dev`
- **Pinned commit**: `faa85b9db4656c4cfcca7ad21a2d0049b18ff85b` (committed `2026-12-18`)
- **Inspected package**: `pixi.js` `v8.24.0`
- **License (SPDX)**: `MIT` (verified in root `LICENSE` and `package.json`)

## PixiJS v7 → v8 Key Differences

| Area | v7 (legacy) | v8 (current pinned) |
|------|-------------|---------------------|
| Initialization | `new Application({ ... })` (sync) | `const app = new Application(); await app.init({ ... });` (async) |
| Canvas element | `app.view` | `app.canvas` |
| Graphics API | `beginFill()` / `drawRect()` / `endFill()` | `rect(x, y, w, h).fill(color)` (fluent) |
| Container leaf rule | Sprites could hold children | Only `Container` subclasses should hold children |
| Backends | WebGL2 | WebGL2 + WebGPU (auto-negotiated via `preference`) |

## Choosing Between `pixijs`, `threejs-fundamentals`, `konva`, `two.js`, `paper.js`, and `p5.js`

| Need | Route to |
|------|----------|
| High-throughput 2D WebGL/WebGPU sprites, filters, particles, or 2D games | **`pixijs`** |
| Profiling and fixing frame drops in an existing PixiJS/Three.js/Phaser game | `game-perf` |
| 3D scenes, PBR materials, GLTF rigs, custom 3D shaders | `threejs-fundamentals` / `react-three-fiber` |
| Interactive Canvas2D design editor with drag/transform handles & hit-testing | `konva` (`threejs-fundamentals` reference) |
| Lightweight SVG/Canvas2D/WebGL geometric illustration scene graph | `two.js` (`threejs-fundamentals` reference) |
| Vector bezier path editing, SVG import/export, boolean path ops | `paper.js` (`threejs-fundamentals` reference) |
| Creative coding, generative art sketches, educational canvas demos | `p5.js` (`threejs-fundamentals` reference) |

## Lifecycle & Performance Checklist

1. Cap `resolution` at `Math.min(window.devicePixelRatio || 1, 2)` with `autoDensity: true`.
2. Reuse pooled `Sprite` objects for particles/bullets instead of `new Sprite()` + `destroy()` per frame.
3. Group textures into atlases/spritesheets to keep draw calls low.
4. Clamp `ticker.deltaMS` (e.g., `<= 50ms`) or use a fixed-timestep accumulator.
5. Call `app.destroy(...)` cleanly on unmount and guard async `init()` against race conditions.
