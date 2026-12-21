# Upstream Reference: `Leonxlnx/cinetic`

- **Repository**: `https://github.com/Leonxlnx/cinetic`
- **Pinned commit**: `3f7836b6b7b49f09c4b9768d8930b1ca8004164b`
- **Commit date**: `2026-12-19T21:40:49Z` (PR #30, GitHub Sponsors docs; v3.0.0)
- **License**: `MIT` (verified in `LICENSE`, copyright `2026 Leonxlnx`)
- **Plugin version**: `3.0.0` (`plugin.json`)

## Upstream Dual-Skill Layout

Upstream packages two distinct skills inside `skills/` (plus editable examples in `examples/jump`, `examples/launch`, `examples/loop`):

1. **`skills/cinetic-studio` (v3, recommended for new films)**:
   - Renderer-agnostic motion-design directing guides (`directing.md`, `launch.md`, `effects.md`, `type-and-vfx.md`, `tools.md`) and a `catalog.json` of source links (no bundled recordings or brand assets).
   - 12 local Python CLI tools under `scripts/`: `fx.py`, `fx_preview.py`, `kinetic.py`, `lettering.py`, `listen.py`, `motion.py`, `review.py`, `rhythm.py`, `sound.py`, `stage.py`, `study.py`, `tempo.py`.
   - Runtime prerequisites: Python 3.10+ and FFmpeg (with `libx264`) plus `ffprobe`.
   - Optional Python packages for the full toolset: `numpy`, `scipy`, `skia-python`, `uharfbuzz`, `opencv-python-headless`. On minimal Ubuntu hosts, upstream also notes `libgl1`, `libegl1`, `libfontconfig1`, and a local sans font for Skia.
   - Default landscape output: `1920 x 1080` at `60 fps`.

2. **`skills/cinetic` (v2, legacy Remotion kit)**:
   - Kept for existing Remotion/React film projects (`kit/`).
   - Runtime prerequisites: Node `22+`, FFmpeg `6+` (with `ffprobe` and `libx264`), and Remotion headless Chromium (downloaded automatically on first render).
   - CPU fallback for unstable GPUs: `CINETIC_GL=swangle`; concurrency knob: `CINETIC_CONCURRENCY` (default `2`); chunked final renders via `--range` and `mux`.

## Security, Privacy, and Licensing Caveats

- **No vendored upstream code**: This operator skill pins metadata and digests only; install upstream separately when running its scripts.
- **No bundled audio or brand assets**: `catalog.json` and the Cinetic 2 `sfx.mjs` workflow point to external recordings/logos that are fetched per film and governed by their own licenses. Always inspect per-track licenses and generate credits (`CREDITS.md`) before publishing.
- **Remotion licensing (Cinetic 2 only)**: Remotion requires a paid Company License for companies with more than 3 people (`https://www.remotion.dev/license`).
- **Private reference handling**: When using `study.py` to inspect third-party reference MP4s, keep extracted excerpts private.
- **Self-contained offline preflight**: `scripts/preflight.py` checks local CLI binaries and optional Python packages via `importlib.util.find_spec` without importing them or touching the network.

## Install Flows (Upstream)

- Standalone Studio skill: `npx skills add Leonxlnx/cinetic --skill cinetic-studio`
- Legacy Remotion kit: `npx skills add Leonxlnx/cinetic --skill cinetic`
- Codex CLI plugin: `codex plugin marketplace add Leonxlnx/cinetic && codex plugin add cinetic@cinetic`
- Claude Code plugin: `/plugin marketplace add Leonxlnx/cinetic` then `/plugin install cinetic@cinetic`

## Routing Boundaries vs Adjacent Skills

| Skill | Primary Scope |
| --- | --- |
| `cinetic` | Operating `Leonxlnx/cinetic` v3 (`cinetic-studio`) and v2 Remotion kit for launch films, product updates, and explainers |
| `remotion-best-practices` | General Remotion React video authoring, compositions, captions, and Lambda rendering |
| `motion-canvas` | TypeScript generator-based procedural 2D diagram/code explainer videos |
| `theatre-js` | Visual keyframe timeline editor/runtime for web DOM, Three.js, and R3F |
| `video-shotcraft` | Ink Press / 2.5D shot-recipe promo cards in Remotion |
| `openmontage` | Multi-stage YAML/Backlot agent-orchestrated video production repository |
