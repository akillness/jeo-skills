---
name: scroll-craft
description: >
  Operate nateherkai/scroll-craft (v0.3.1, MIT), the agent skill and Claude Code plugin
  (nateherk-design) for building scroll-driven landing pages, dimensional layered heroes, and
  scrubbed-video narratives. Use when planning a 6-dimension unique page grammar from EXAMPLES.md
  (grammar, nav treatment, hero device, act-sequence shape, close pattern, signature move — differ
  on >=4 of 6 dimensions), art-directing separate phone layouts, encoding dense-keyframe scrubbing
  clips via upstream encode.sh (full FFmpeg build required, -g 8 desktop / -g 4 mobile, audio
  stripped), or gating optional paid kie.ai media keys. Differentiate from motion-primitives (UI
  spring primitives), theatre-js (keyframe timeline editor), cinetic (launch-film videos), and
  threejs-fundamentals (imperative 3D). Triggers on: scroll-craft, scrollcraft, scrollytelling,
  scroll-driven landing page, nateherkai/scroll-craft.
allowed-tools: Read Glob Grep Bash
compatibility: Node.js, full FFmpeg build (for scrubbing clip encoding), and browser visual inspection. Offline preflight runs in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/nateherkai/scroll-craft
  upstream_commit: 75d81f74e83692add18cd7a8a8e078b8a887a579
  pinned_at: "2026-12-23"
---

# Scroll Craft (`nateherkai/scroll-craft`)

Source-pinned operator guide for `nateherkai/scroll-craft` (`v0.3.1`, `MIT`, commit `75d81f74e83692add18cd7a8a8e078b8a887a579`). Covers the scroll-driven landing page workflow, 6-dimension uniqueness registry (`EXAMPLES.md`), dense-GOP video scrubbing encoding (`encode.sh`), and optional paid media key gating. Zero upstream engine or media files are vendored in `jeo-skills`.

## When to use this skill

- Designing and building a scroll-driven landing page or dimensional hero with independent depth planes, pinned/scrubbed acts, and a bespoke signature move.
- Preventing template repetition by checking a planned build against the 6-dimension fingerprint registry in `EXAMPLES.md`.
- Preparing scrubbing-friendly MP4 video clips (dense keyframes, stripped audio, desktop + mobile variants) using upstream `encode.sh`.
- Evaluating Claude Code plugin installation (`nateherk-design` from `.claude-plugin/marketplace.json`) or gating optional kie.ai media generation credentials.
- **Sibling Routing**:
  - React UI component transitions and micro-interactions: `motion-primitives`
  - Visual keyframe timeline authoring for web/R3F: `theatre-js`
  - Launch-film and explainer video production: `cinetic` and `remotion-best-practices`
  - Declarative React 3D or imperative Three.js worlds: `react-three-fiber` and `threejs-fundamentals`
  - General anti-slop page critique: `design-taste-frontend` and `frontend-design`

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/scroll-craft` to verify pinned SHA-256 digests in `references/source.json`.

2. **Clear the 6-dimension uniqueness gate (`EXAMPLES.md`)**:
   - Before coding, score the plan across all 6 dimensions: **grammar**, **nav treatment**, **hero device**, **act-sequence shape**, **close pattern**, and **signature move**.
   - Require the new build to differ from **every** prior row in `EXAMPLES.md` on at least **4 of 6 dimensions** individually (not on average). Revise the plan if it collides instead of editing prior rows.

3. **Design desktop and phone compositions separately**:
   - Define opening, midpoint, and exit states for each depth plane, contact anchor, and scroll act.
   - Use authentic brand assets first; inspect contrast, wrapping, and touch usability at phone widths (`390px`) plus desktop widths, and provide a readable `prefers-reduced-motion` fallback.

4. **Encode scrubbing video clips with a full FFmpeg build**:
   - Upstream `plugins/nateherk-design/skills/scroll-craft/scripts/encode.sh` strips audio and encodes dense keyframes for responsive seeking:
     - Desktop master: `1080p`, `-g 8`, default `crf 20` (use `22-23` via 4th arg or `SCROLLCRAFT_CRF` for grain/smoke-heavy scenes).
     - Mobile variant: `720p`, `-g 4`, `crf 24`.
   - Ensure a full FFmpeg build (not a stripped Remotion/Electron `ffmpeg` missing `scale`/`fps`/`tile` filters) is first on `PATH`.

5. **Gate optional paid media APIs and secrets**:
   - Upstream `.env.example` covers optional external media generation keys (such as `kie.ai`). Ask for explicit user approval before spending paid generation credits, and never commit `.env` files, API keys, or private client form data.

## Examples

- **Encode desktop and mobile scrubbing clips from a local checkout**:
  ```bash
  bash /abs/path/to/scroll-craft/plugins/nateherk-design/skills/scroll-craft/scripts/encode.sh input.mp4 hero.mp4
  bash /abs/path/to/scroll-craft/plugins/nateherk-design/skills/scroll-craft/scripts/encode.sh input.mp4 hero-m.mp4 mobile
  SCROLLCRAFT_CRF=23 bash /abs/path/to/scroll-craft/plugins/nateherk-design/skills/scroll-craft/scripts/encode.sh grain.mp4 grain-out.mp4 desktop
  ```
- **Verify a local `nateherkai/scroll-craft` checkout**:
  ```bash
  python3 scripts/preflight.py --repo /abs/path/to/scroll-craft --json
  ```

## Best practices

- Never rely on sparse-GOP playback encodes for wheel-driven scrubbing; dense keyframes trade bytes for seek responsiveness.
- Keep audio stripped from scrubbed clips to prevent autoplay-policy errors and wasted payload.
- Visually inspect desktop, mobile, and reduced-motion scroll states before declaring a build complete.
- Treat client assets and `.env` credentials strictly out-of-band; never vendor them into a skill package.

## References

- [references/upstream.md](references/upstream.md) — pinned commit metadata, plugin manifest, `EXAMPLES.md` uniqueness dimensions, and `encode.sh` flags.
- [references/source.json](references/source.json) — SHA-256 digests and GitHub blob URLs for audited upstream files.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — authored routing, uniqueness-gate, encoding, and secret-gating eval scenarios.
