---
name: theatre-js
description: >
  Operate theatre-js/theatre (v0.7.0, multi-license: @theatre/core and @theatre/r3f are Apache-2.0,
  while @theatre/studio is AGPL-3.0-only!), the visual timeline and keyframe animation editor and
  runtime for web DOM, SVG, Three.js, and React Three Fiber choreography. Use when configuring
  getProject/sheet/sheet.object props, authoring keyframes in Theatre Studio, exporting JSON state
  for production builds WITHOUT bundling AGPL @theatre/studio, or animating cameras/lights/DOM
  properties. Differentiate from motion-primitives (UI state/spring animations), remotion-best-practices
  (React video rendering), and motion-canvas (TypeScript generator explainer videos). Note upstream
  maintenance status (last commit 2024-04-11) and @theatre/r3f's R3F v8 peer constraint. Triggers on:
  theatre-js, theatre.js, @theatre/core, @theatre/studio, @theatre/r3f, keyframe timeline editor,
  theatre sheet object.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. @theatre/core is Apache-2.0; @theatre/studio is AGPL-3.0-only (keep out of production bundles unless complying with AGPL-3.0). @theatre/r3f peer-depends on @react-three/fiber ^8.13.6.
license: Apache-2.0 AND AGPL-3.0-only
metadata:
  version: "1.0.0"
  source: https://github.com/theatre-js/theatre
  upstream_commit: 6ea82b938ea49609489f6377ded693ccc6ee8f5b
  pinned_at: "2026-12-21"
---
# Theatre.js (`theatre-js/theatre`)

Source-pinned operator guide for `theatre-js/theatre` (`v0.7.0`, last upstream commit `2024-04-11`), covering **per-package license compliance (`@theatre/core` `Apache-2.0` vs `@theatre/studio` `AGPL-3.0-only`)**, project/sheet/object animation wiring, JSON state export for production, and camera/light/DOM choreography.

## When to use this skill

- Design keyframed motion timelines for Three.js/R3F cameras, lights, hero meshes, or DOM/CSS transforms with a visual graph/curve editor.
- Strip `@theatre/studio` from production builds and play back exported JSON state using only `@theatre/core`.
- **License & Maintenance Boundary**:
  - `@theatre/core` (`v0.7.0`): **`Apache-2.0`** (safe for commercial production runtime).
  - `@theatre/r3f` (`v0.7.0`): **`Apache-2.0`** (peer-depends on `@react-three/fiber ^8.13.6`, React `>=17.0.2`, `three >=0.155.0` — check before pairing with R3F v9 / React 19!).
  - `@theatre/studio` (`v0.7.0`): **`AGPL-3.0-only`** (dev/authoring UI ONLY — do **not** ship `@theatre/studio` in proprietary/commercial production bundles without satisfying AGPL-3.0!).
  - Upstream repo last commit is **`2024-04-11`**; confirm active compatibility with your React/Three.js/bundler versions before adopting.
- **Routing Boundary**: use `motion-primitives` (or `motion`) for UI state/spring transitions; use `remotion-best-practices` for programmatic React video renders; use `motion-canvas` for TypeScript generator diagram explainers; use `react-three-fiber` / `threejs-fundamentals` for core 3D rendering setup.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`** (pass `--project /abs/path/to/app` to inspect `package.json` for `@theatre/core`, `@theatre/studio`, and `@theatre/r3f` safely without executing Node/npm).
2. **Enforce the license split in bundling**: keep `@theatre/studio` as a `devDependency` and guard `studio.initialize()` behind `import.meta.env.DEV` (or dynamic dev-only import) so production builds contain only `@theatre/core` (`Apache-2.0`) and your exported JSON state file.
3. **Model state cleanly with `getProject` → `sheet` → `sheet.object`**: define strongly typed prop schemas (`types.number`, `types.compound`, `types.rgba`, `types.boolean`), attach `obj.onValuesChange(...)` to mutate refs/DOM transforms directly (avoid React `setState` on every keyframe tick), and clean up subscriptions on unmount.
4. **Export state JSON for deterministic production playback**: author curves in Studio, export the project state JSON into the repo (e.g., `state.json`), and load it via `getProject("MyProject", { state })` in production. Control playback via `sheet.sequence.play({ iterationCount, range })` or scrub `sheet.sequence.position` from scroll/UI progress.
5. **Check R3F peer compatibility before adding `@theatre/r3f`**: `@theatre/r3f@0.7.0` pins `@react-three/fiber: ^8.13.6`. On React 19 + R3F v9 apps, drive Three.js/R3F object refs directly from `@theatre/core`'s `onValuesChange` instead of installing `@theatre/r3f` with mismatched peers.
6. **Respect `prefers-reduced-motion: reduce`**: jump `sheet.sequence.position` to the readable keyframe/rest state or pause auto-playing sequences when reduced motion is requested, and verify bundle output contains zero `@theatre/studio` code in production.

## References

- [references/upstream.md](references/upstream.md) — pinned commit coordinates, verified per-package license table (`Apache-2.0` vs `AGPL-3.0-only`), peer matrix, and routing boundaries.
- [references/source.json](references/source.json) — audited SHA-256 digests and GitHub blob URLs for selected upstream files (including both `packages/core/LICENSE` and `packages/studio/LICENSE`).
- [evals/evals.json](evals/evals.json) — authored routing and safety scenarios (not executed runtime benchmarks).
- [scripts/preflight.py](scripts/preflight.py) — offline tool-discovery, `package.json` inspection, and selected-file pin checker.
