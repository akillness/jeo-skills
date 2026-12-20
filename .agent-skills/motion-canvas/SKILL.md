---
name: motion-canvas
description: >
  Operate motion-canvas/motion-canvas (@motion-canvas/core and @motion-canvas/2d v3.17.2, MIT), the TypeScript generator-based procedural 2D animation library and real-time Vite editor for technical explainer and architecture-diagram videos. Use when authoring makeScene2D scenes, reactive signals (createSignal), refs (createRef), generator flow combinators (all, sequence, chain, waitUntil), Code diff animations, voice-over synced timelines, Vite editor previews, or image-sequence and FFmpeg exports. Choose motion-canvas for TypeScript diagrams and code explainers; route Python LaTeX math animations to manim, and route React/HTML UI, video footage, captions, or Lambda rendering to remotion-best-practices. Triggers on: motion-canvas, motion canvas, makeScene2D, createSignal, motion-canvas 2d, typescript explainer video, code diff animation.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream Motion Canvas projects require Node.js, npm, Vite (@motion-canvas/vite-plugin), @motion-canvas/core, @motion-canvas/2d, and FFmpeg for final video encoding.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/motion-canvas/motion-canvas
  upstream_commit: 7b91435c301d530351dcf5ebb91dd139c002e405
  pinned_at: "2026-12-20"
---
# Motion Canvas (`motion-canvas/motion-canvas`)

Source-pinned operator guide for `motion-canvas/motion-canvas` (`@motion-canvas/core` and `@motion-canvas/2d` `v3.17.2`, `MIT`), covering TypeScript generator-based explainer scenes, Vite editor workflows, FFmpeg export, and offline manifest preflight checks.

## When to use this skill

- Operate motion-canvas/motion-canvas (@motion-canvas/core and @motion-canvas/2d v3.17.2, MIT), the TypeScript generator-based procedural 2D animation library and real-time Vite editor for technical explainer and architecture-diagram videos. Use when authoring makeScene2D scenes, reactive signals (createSignal), refs (createRef), generator flow combinators (all, sequence, chain, waitUntil), Code diff animations, voice-over synced timelines, Vite editor previews, or image-sequence and FFmpeg exports. Choose motion-canvas for TypeScript diagrams and code explainers; route Python LaTeX math animations to manim, and route React/HTML UI, video footage, captions, or Lambda rendering to remotion-best-practices. Triggers on: motion-canvas, motion canvas, makeScene2D, createSignal, motion-canvas 2d, typescript explainer video, code diff animation.
- **License & Boundary**: `MIT` (copyright 2022 motion-canvas); keep zero upstream source or rendered media vendored in `jeo-skills`. Choose `motion-canvas` for TypeScript diagrams and code-diff explainers; route Python LaTeX math/equation animations to `manim`, and route React/HTML UI, video footage, captions, or Lambda rendering to `remotion-best-practices`.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`** — verify `node`, `npm`, `npx`, `vite`, `ffmpeg`, and `git`, and inspect any existing project `package.json` for `@motion-canvas/core`, `@motion-canvas/2d`, and `@motion-canvas/vite-plugin` versions.
2. **Configure project wiring cleanly**: scaffold new projects with `npm init @motion-canvas@latest` (via `@motion-canvas/create`), or inspect `vite.config.ts` (`motionCanvas()` plugin) and `src/project.ts` (`makeProject({ scenes, audio })`) before adding scenes.
3. **Author deterministic TypeScript generator scenes**: wrap scenes in `makeScene2D(function* (view) { ... })`, bind nodes with `createRef<T>()`, drive dependent geometry/layout reactively with `createSignal(...)`, and orchestrate timing with `all`, `sequence`, `chain`, `delay`, `loop`, and `waitFor`.
4. **Animate code diffs and sync voice-over markers**: use `<Code>` nodes with diff/selection transitions for technical walkthroughs, and anchor scene beats with `yield* waitUntil('marker')` so timing adjusts directly against the audio waveform in the Vite editor without hardcoded sleeps.
5. **Preview in Vite and export predictably**: run the real-time Vite editor (`npm start` / `npx vite`) for timeline scrubbing and marker tuning; export image sequences directly or use `@motion-canvas/ffmpeg` / an explicit offline `ffmpeg` muxing command without blocking the dev server.
6. **Gate installs, long-running servers, and heavy renders**: obtain explicit user confirmation before installing packages, starting persistent dev servers, or running full high-resolution FFmpeg encodes.

## References

- [references/upstream.md](references/upstream.md) — pinned commit coordinates, package matrix, and 3-way engine selection table (`motion-canvas` vs `manim` vs `remotion-best-practices`).
- [references/source.json](references/source.json) — audited SHA-256 digests and GitHub blob URLs for selected upstream files.
- [evals/evals.json](evals/evals.json) — authored routing and safety scenarios (not executed runtime benchmarks).
- [scripts/preflight.py](scripts/preflight.py) — offline tool-discovery and selected-file pin checker.
