---
name: pixijs
description: >
  Operate pixijs/pixijs (pixi.js v8.24.0, MIT), the high-performance 2D WebGL/WebGPU renderer
  for interactive web graphics, games, data visualizations, and particle-heavy canvases. Use
  when creating or debugging PixiJS v8 Application instances with async await app.init(),
  Container/Sprite/Graphics/Text display objects, Assets bundle loading, Ticker/fixed-timestep
  loops, sprite pooling, texture atlases, resolution/DPR capping, or destroy() resource cleanup.
  Route profiling and frame-drop audits to game-perf; use threejs-fundamentals or react-three-fiber
  for 3D scenes, and consult web-2d-3d-renderers for two.js/konva vector or editor canvases.
  Triggers on: pixijs, pixi.js, pixi v8, Application init, Pixi Sprite, Pixi Graphics,
  texture atlas pixi, 2d webgl renderer.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream pixi.js v8 requires a modern WebGL2/WebGPU browser runtime and Node.js/npm for bundled builds.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/pixijs/pixijs
  upstream_commit: faa85b9db4656c4cfcca7ad21a2d0049b18ff85b
  pinned_at: "2026-12-21"
---
# PixiJS (`pixijs/pixijs`)

Source-pinned operator guide for `pixijs/pixijs` (`pixi.js` `v8.24.0`, `MIT`), covering v8 async initialization, display-tree primitives, asset bundles, ticker/pooling hygiene, and clean teardown.

## When to use this skill

- Build, migrate (v7 → v8), or debug a 2D WebGL/WebGPU canvas using `Application`, `Container`, `Sprite`, `Graphics`, `Text`, `Assets`, or `app.ticker`.
- Implement sprite pooling, texture atlases/spritesheets, DPR clamping, or offscreen/unmount cleanup for long-running 2D apps or games.
- **Boundary**: route frame-drop profiling and GC spike repair to `game-perf` (and page-level offscreen animation audits to `optimize-web-animations`). Use `threejs-fundamentals` or `react-three-fiber` for 3D scenes; use `two.js` / `konva` (in `threejs-fundamentals/references/web-2d-3d-renderers.md`) for lightweight SVG vector scenes or drag-and-drop Canvas2D design editors; use `paper.js` / `p5.js` for bezier boolean geometry or generative sketches.
- **License**: `MIT` — keep zero upstream source vendored in `jeo-skills`.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`** (pass `--project /abs/path/to/app` to inspect `package.json` for `pixi.js` version safely without executing Node/npm).
2. **Use the PixiJS v8 async init contract**: instantiate `const app = new Application()`, then `await app.init({ resizeTo, backgroundAlpha, resolution: Math.min(window.devicePixelRatio || 1, 2), autoDensity: true, antialias })`, and only then append `app.canvas` (not the removed v7 `app.view`). Handle React StrictMode double-mounts with a cancelled flag and cleanup.
3. **Structure the display tree and graphics efficiently**: group layers in `Container` instances, build reusable `Graphics` with the v8 fluent API (`rect(...).fill(...)`), prefer bitmap/MSDF text for rapidly mutating counters, and avoid recreating `Text` or `Graphics` geometry every frame.
4. **Load assets through `Assets` bundles**: preload textures and spritesheets via `Assets.init()` / `Assets.addBundle()` / `Assets.loadBundle()` (or `Assets.load()`), pack repeated sprites into texture atlases to minimize draw calls, and unload unused bundles with `Assets.unloadBundle()`.
5. **Run one deterministic ticker and pool hot objects**: attach updates to `app.ticker` (never stack a competing `requestAnimationFrame`), cap frame delta (`const dt = Math.min(ticker.deltaMS / 1000, 0.05)`) or use a fixed-timestep accumulator for physics/gameplay, and reuse pooled `Sprite` instances instead of allocating/destroying every tick.
6. **Destroy cleanly and respect reduced motion**: on unmount/route exit call `app.destroy({ removeView: true }, { children: true, texture: true })` (or preserve shared textures intentionally when cached in `Assets`), stop background tickers when offscreen, and guard continuous ambient motion with `prefers-reduced-motion: reduce`.

## References

- [references/upstream.md](references/upstream.md) — pinned commit coordinates, v7→v8 checklist, and differentiation vs `threejs-fundamentals`, `konva`, `two.js`, `paper.js`, `p5.js`, and `game-perf`.
- [references/source.json](references/source.json) — audited SHA-256 digests and GitHub blob URLs for selected upstream files.
- [evals/evals.json](evals/evals.json) — authored routing and safety scenarios (not executed runtime benchmarks).
- [scripts/preflight.py](scripts/preflight.py) — offline tool-discovery, `package.json` inspection, and selected-file pin checker.
