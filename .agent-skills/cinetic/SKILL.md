---
name: cinetic
description: >
  Operate Leonxlnx/cinetic (v3.0.0, MIT), the launch-film, product-update, and visual explainer
  motion-design suite for coding agents. Covers Cinetic Studio v3 (renderer-agnostic directing,
  kinetic lettering, compositing effects, pace review, and local mix comparison using Python 3.10+
  and FFmpeg/ffprobe with optional numpy, scipy, skia-python, uharfbuzz, opencv-python-headless)
  and the legacy Cinetic 2 Remotion kit (Node 22+, FFmpeg 6+, Remotion dual-tier license).
  Differentiate from remotion-best-practices (general Remotion React API), motion-canvas
  (TypeScript generator explainers), theatre-js (web keyframe timeline editor), and video-shotcraft
  (Ink Press 2.5D shot cards). Triggers on: cinetic, cinetic-studio, cinetic v3, Leonxlnx/cinetic,
  launch film, product update video.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Studio tools use Python 3.10+ and FFmpeg/ffprobe (optional numpy, scipy, skia-python, uharfbuzz, opencv-python-headless). Legacy Cinetic 2 kit uses Node 22+, FFmpeg 6+, and Remotion.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/Leonxlnx/cinetic
  upstream_commit: 3f7836b6b7b49f09c4b9768d8930b1ca8004164b
  pinned_at: "2026-12-22"
---
# Cinetic (`Leonxlnx/cinetic`)

Source-pinned operator guide for `Leonxlnx/cinetic` (`v3.0.0`, MIT, pinned commit `3f7836b6b7b49f09c4b9768d8930b1ca8004164b`), which ships **Cinetic Studio** (`skills/cinetic-studio`, portable v3 directing and local Python/FFmpeg review suite) alongside the legacy **Cinetic 2** Remotion kit (`skills/cinetic`).

## When to use this skill

- Install, verify prerequisites for, or operate `Leonxlnx/cinetic` to produce launch films, product updates, feature demos, or visual explainers with editable source code.
- Choose between **Cinetic Studio v3** (`cinetic-studio`, default for new films) and the **Cinetic 2 Remotion kit** (`cinetic`, for existing Remotion/React film projects).
- **License & Asset Caveats**:
  - The skill suite itself is **`MIT`**.
  - **Third-party audio & assets**: Cinetic's sound/music catalogs link to external recordings under their own licenses (no recordings or brand assets are bundled). Check each recording's license and emit required credits before publishing.
  - **Remotion engine (Cinetic 2 kit only)**: Remotion is free for individuals and companies up to 3 people; larger organizations need a Remotion Company License (`https://www.remotion.dev/license`).
- **Routing Boundary**: use `remotion-best-practices` for general Remotion React authoring and Lambda rendering; use `motion-canvas` for TypeScript generator diagram explainers; use `theatre-js` for interactive DOM/Three.js/R3F keyframe timelines; use `video-shotcraft` for Ink Press / 2.5D shot-recipe promo cards; use `openmontage` for multi-stage YAML/Backlot agentic video pipelines.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`** (checks Python, `ffmpeg`, `ffprobe`, `node`, `npx`, `git`, and optional Studio Python packages via `importlib.util.find_spec` without importing or executing upstream code; pass `--repo /abs/path/to/cinetic` to verify pinned SHA-256 digests, or `--project /abs/path/to/app` to inspect `package.json` for `remotion`).
2. **Choose the right upstream surface**:
   - **New films (default)**: install `cinetic-studio` (`npx skills add Leonxlnx/cinetic --skill cinetic-studio`), or add the plugin (`codex plugin marketplace add Leonxlnx/cinetic && codex plugin add cinetic@cinetic`, or Claude Code `/plugin marketplace add Leonxlnx/cinetic` then `/plugin install cinetic@cinetic`).
   - **Existing Remotion projects**: install the legacy `cinetic` skill (`npx skills add Leonxlnx/cinetic --skill cinetic`) and verify Node 22+ and FFmpeg 6+ (with `libx264`).
3. **Prepare local rendering tools inside a project environment** (never pollute global Python):
   - Studio v3 direction guides work with any renderer. The bundled local tools require Python 3.10+ and FFmpeg with `libx264` and `ffprobe`.
   - For full Studio compositing/lettering/tracking/audio comparison, install optional packages in a project venv: `python -m pip install numpy scipy skia-python uharfbuzz opencv-python-headless`. On minimal Linux hosts, add `libgl1 libegl1 libfontconfig1` and a local sans font for Skia.
4. **Keep film outputs and assets separate from the skill folder**: write generated frames, mixes, contact sheets, and `out/` artifacts inside a dedicated film project directory. Use `sound.py` / `listen.py` for local mix comparisons, `study.py` for reference-timing comparisons (keep third-party excerpts private), and `tempo.py` / `review.py` for pace and export checks.
5. **Handle GPU instability and licensing explicitly**: for the Cinetic 2 Remotion kit, fall back to CPU rendering (`CINETIC_GL=swangle`) and chunk long finals (`--range`) if headless Chromium hits GPU limits; check `CREDITS.md` and per-track licenses before delivering any film.
6. **Verify isolated upstream checkout before running scripts**: pin or inspect the checkout with `preflight.py --repo <abs-path>` and keep upstream's `evals/studio.py` isolated from production repositories.

## References

- [references/upstream.md](references/upstream.md) — pinned commit coordinates, dual-skill architecture (`cinetic-studio` vs `cinetic`), local tool dependencies, audio/license caveats, and routing boundaries.
- [references/source.json](references/source.json) — audited SHA-256 digests and GitHub blob URLs for selected upstream files.
- [evals/evals.json](evals/evals.json) — authored routing, license, and preflight scenarios (not executed runtime benchmarks).
- [scripts/preflight.py](scripts/preflight.py) — offline tool/module discovery, optional `package.json` inspection, and selected-file pin checker.
