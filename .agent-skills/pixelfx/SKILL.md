---
name: pixelfx
description: >
  Operate patch-gg/pixelfx, a zero-dependency MIT library of 244 code-written pixel art effects and animations (61 acted character effects, 12 chained moves with wind-up, hitstop freeze, and recovery) plus a Claude Code skill for authoring and exporting effects. Use when installing pixelfx, calling createFrame/createFx/createAct/composite in JS games, swapping hex palette ramps, or exporting transparent PNG sprite sheets + Aseprite JSON via node tools/render.mjs / sheets.mjs / act.mjs. Do not use for full procedural WebGL2 pixel scenes (route to pixelcore) or snapping AI PNGs to pixel grids (route to mono-pix). Triggers on: pixelfx, pixel art vfx library, pixel sprite sheet effects, tools/render.mjs, createAct pixelfx.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream uses zero-dependency JavaScript with Node.js tooling (tools/render.mjs, sheets.mjs, act.mjs).
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/patch-gg/pixelfx
  upstream_commit: 5294518ce7c72e48b6100a744596e0acf57f2826
  pinned_at: "2026-12-10"
---
# PixelFX (`patch-gg/pixelfx`)

Source-pinned operator guide for `patch-gg/pixelfx` (MIT), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate patch-gg/pixelfx, a zero-dependency MIT library of 244 code-written pixel art effects and animations (61 acted character effects, 12 chained moves with wind-up, hitstop freeze, and recovery) plus a Claude Code skill for authoring and exporting effects. Use when installing pixelfx, calling createFrame/createFx/createAct/composite in JS games, swapping hex palette ramps, or exporting transparent PNG sprite sheets + Aseprite JSON via node tools/render.mjs / sheets.mjs / act.mjs. Do not use for full procedural WebGL2 pixel scenes (route to pixelcore) or snapping AI PNGs to pixel grids (route to mono-pix). Triggers on: pixelfx, pixel art vfx library, pixel sprite sheet effects, tools/render.mjs, createAct pixelfx.
- Boundary: Gate npm package installs, Claude Code plugin installs (`/plugin marketplace add patch-gg/pixelfx`), and batch sprite-sheet generation with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Check Node.js and npm availability before installing or running `tools/` scripts**
3. **Install from GitHub (`npm i github:patch-gg/pixelfx`) or copy `src/core` and desired `fx/` modules into JS engines (Phaser, PixiJS, Kaplay, Three.js)**
4. **Render single effects, GIFs with custom hex palette ramps, or Aseprite-compatible sprite sheets (`node tools/render.mjs ice/frost-nova --sheet`, `node tools/sheets.mjs`, `node tools/act.mjs <id> --sheet`)**
5. **Author new effects using `node tools/new.mjs <category>/<name>` and follow the draft -> render -> inspect -> refine loop from `skills/pixelfx`**
6. **Gate `npm i`, `/plugin install pixelfx@pixelfx`, and bulk `sheets/` generation with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
