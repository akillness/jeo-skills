# Motion Canvas Upstream Reference

- **Repository**: <https://github.com/motion-canvas/motion-canvas>
- **Pinned Commit**: `7b91435c301d530351dcf5ebb91dd139c002e405` (`2026-07-02`, `@motion-canvas/core` & `@motion-canvas/2d` `v3.17.2`)
- **License**: `MIT` (copyright 2022 motion-canvas)
- **Primary Interface**: `cli`

## Installation & Setup

- Scaffold a standalone project: `npm init @motion-canvas@latest` (uses `@motion-canvas/create` `v3.17.2`)
- Core packages: `@motion-canvas/core`, `@motion-canvas/2d`, `@motion-canvas/ui`, `@motion-canvas/vite-plugin`, optional `@motion-canvas/ffmpeg` exporter and `@motion-canvas/player` embeddable web component
- Start the real-time Vite editor: `npm start` (or `npx vite`)
- Export workflow: render PNG/image sequences directly from the editor or wire `@motion-canvas/ffmpeg` / external `ffmpeg` muxing for final MP4/WebM with voice-over audio.

## Core Architecture & Engine Selection Matrix

- **Scene & Reactivity**: `makeScene2D(function* (view) { ... })`, refs via `createRef<Node>()`, reactive values via `createSignal(...)`, layout containers (`Layout`, `Rect`, `Txt`, `Line`, `Circle`, `Code`).
- **Generator Timing Combinators**: `yield* all(...)`, `yield* sequence(delay, ...)`, `yield* chain(...)`, `yield* delay(...)`, `yield* loop(...)`, `yield* waitFor(...)`, and `yield* waitUntil('cue')` to synchronize visuals to editor time events placed over voice-over audio waveforms.
- **Code & Diff Blocks**: Animate syntax-highlighted source edits with `<Code>` and `code().code.replace(...)` / selection highlighting for technical walkthroughs.

| Engine Skill | Best Fit | Authoring Model | Preview & Export |
|--------------|----------|-----------------|------------------|
| **`motion-canvas`** | Architecture diagrams, vector explainers, code-diff walkthroughs synced to voice-over | TypeScript generators (`makeScene2D`, signals, refs) | Vite live editor + PNG sequence / FFmpeg |
| **`manim`** | Equations, proofs, linear algebra, geometry, LaTeX-heavy math/CS animations | Python OOP scenes (`Scene`, `MathTex`, `ValueTracker`) | CLI renders (`-ql`/`-qh`/`-qk`) via Cairo/Pango/FFmpeg |
| **`remotion-best-practices`** | Product/UI videos, footage + captions, data-driven batch videos, web embeds, Lambda rendering | React components (`useCurrentFrame`, `interpolate`, `<Sequence>`) | Remotion Studio + bundled Chromium CLI / Lambda |
