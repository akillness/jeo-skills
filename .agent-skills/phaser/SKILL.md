---
name: phaser
description: >
  Operate phaserjs/phaser, the MIT-licensed HTML5 2D game framework supporting Canvas and WebGL rendering, Arcade and Matter physics, scenes, sprites, tilemaps, input, audio, and React/Vue/TypeScript integrations. Use when building 2D browser games, YouTube Playables, or Discord Activities with npm install phaser and upstream skills/. Do not use for 3D Three.js games (route to threejs-game-skills), procedural WebGL2 lit pixel scenes (route to pixelcore), or frame-drop profiling audits (route to game-perf). Triggers on: phaser, phaserjs, phaser 2d game, arcade physics phaser, phaser scene.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream runs in browser Canvas/WebGL via Node.js/npm/Vite or CDN.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/phaserjs/phaser
  upstream_commit: 6ec1b74c19b97045f2df23f7a3658fcd15d81ace
  pinned_at: "2026-12-10"
---
# Phaser (`phaserjs/phaser`)

Source-pinned operator guide for `phaserjs/phaser` (MIT), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate phaserjs/phaser, the MIT-licensed HTML5 2D game framework supporting Canvas and WebGL rendering, Arcade and Matter physics, scenes, sprites, tilemaps, input, audio, and React/Vue/TypeScript integrations. Use when building 2D browser games, YouTube Playables, or Discord Activities with npm install phaser and upstream skills/. Do not use for 3D Three.js games (route to threejs-game-skills), procedural WebGL2 lit pixel scenes (route to pixelcore), or frame-drop profiling audits (route to game-perf). Triggers on: phaser, phaserjs, phaser 2d game, arcade physics phaser, phaser scene.
- Boundary: Gate `npm install phaser`, template downloads, and local dev server launches with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Verify Node.js and `npm` availability before scaffolding a Phaser TypeScript/JavaScript project**
3. **Install Phaser (`npm install phaser`) and structure scenes cleanly (`preload`, `create`, `update`, `Phaser.Scene`) with explicit scale/physics configuration**
4. **Choose Arcade Physics for fast AABB platformers/top-down games or Matter.js when rigid-body polygons/constraints are required; inspect upstream `skills/` guides when available**
5. **Verify game loops in a real browser (`playwright` or `game-perf` checks) for asset preloading errors, resize scaling, and delta-time stability**
6. **Gate `npm install`, template clones, and local preview servers with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
