---
name: open-3d-skills
description: >
  Operate Moh4696/open-3d-skills (1.1.0, MIT), a pinned collection of 9 agent skills for 3D and
  animated websites: threejs-scene, scroll-film, alpha-cutout, cursor-rig, exploded-view,
  render-reel, motion-assets, site-check, and frame-capture. Use via safe pinned-commit manual
  checkout and selective linking only (never remote pipe-to-shell installers) when building
  code-only Three.js worlds, stacked-alpha Safari video, cursor-tracking characters, exploded
  product views, render-look product reels, or 60 fps virtual-clock browser captures. Do not
  use for low-level Three.js API lessons (threejs-fundamentals, threejs-shaders), the 386-page
  3D asset handbook (3d-vibe-coding), or blueprint explainers (inkworks). Triggers on:
  open-3d-skills, Moh4696/open-3d-skills, threejs-scene, scroll-film, alpha-cutout,
  cursor-rig, exploded-view, render-reel, frame-capture, site-check.
allowed-tools: Read Glob Grep Bash
compatibility: Safe manual checkout requires git; optional helper scripts use Python (playwright, pillow>=10, numpy>=1.24, opencv-python-headless>=4.8) and ffmpeg. Preflight runs offline in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/Moh4696/open-3d-skills
  upstream_commit: abb53d2322de84e18c644c4fb43bbddd2cb6ca7e
  pinned_at: "2026-12-30"
---
# Open 3D Skills (`Moh4696/open-3d-skills`)

Source-pinned operator guide for [`Moh4696/open-3d-skills`](https://github.com/Moh4696/open-3d-skills) manifest `1.1.0` (commit `abb53d2322de84e18c644c4fb43bbddd2cb6ca7e`, `MIT`). Coordinates safe, pinned-commit adoption of its **9** web 3D production sub-skills (note the GitHub repo description still says "Eight", while `skills/`, `CHANGELOG.md`, `gemini-extension.json`, and `.claude-plugin/marketplace.json` ship 9). Zero upstream source files, scripts, or media are vendored in `jeo-skills`.

## When to use this skill

- Adopt one or more of the 9 verified `open-3d-skills` sub-skills from a pinned commit for end-to-end 3D and animated websites.
- Build code-only Three.js hero worlds (`threejs-scene`), exploded machine explainers (`exploded-view`), or fast render-look product reels (`render-reel`).
- Deliver scroll-scrubbed films (`scroll-film`), Safari-compatible stacked-alpha transparent video (`alpha-cutout`), or cursor-following illustrated characters (`cursor-rig`).
- Plan AI motion assets with cost budgets (`motion-assets`), run headless Chromium/WebKit WebGL QA (`site-check`), or record virtual-clock 60 fps MP4 comparisons (`frame-capture`).
- **Explicit Routing Boundaries**:
  - Low-level Three.js API fundamentals, materials, shaders, loaders, and post-processing -> existing `threejs-*` family (`threejs-fundamentals`, `threejs-materials`, `threejs-shaders`, `threejs-loaders`, `threejs-postprocessing`).
  - 386-page 3D asset production handbook (image-to-3D, retopology, decimation, rigging, troubleshooting) -> `3d-vibe-coding`.
  - Engineering-blueprint schematic explainers (`Moh4696/inkworks-skill`) -> `inkworks`.
  - React/GSAP scroll choreography -> `scroll-craft` / `cinematic-scroll-storytelling`.

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/open-3d-skills` (on macOS use `/private/tmp`) to verify the 8 pinned SHA-256 digests in `references/source.json`. Tool discovery is offline and sets `runtime_verified: false`.

2. **Use the safe pinned-commit manual workflow ONLY (strict security rule)**:
   - Upstream `install.sh` advertises a remote pipe-to-shell installer that **must never be executed or copied**.
   - Instead, clone normally, check out the exact audited commit `abb53d2322de84e18c644c4fb43bbddd2cb6ca7e`, inspect the target `skills/<name>/` files and scripts, and copy or symlink only the sub-skill(s) you need.
   - Install optional helper dependencies only inside an isolated virtual environment after reviewing `requirements.txt` (`playwright`, `pillow>=10`, `numpy>=1.24`, `opencv-python-headless>=4.8`) plus system `ffmpeg`.

3. **Select only the needed sub-skill from the 9 verified entries**:
   - `threejs-scene`: code-built Three.js scenes (procedural geometry, canvas textures, sky/sun, shadows, AO/bloom, quality tiers).
   - `scroll-film`: scroll-scrubbed camera/product film sections with holds, mobile budgets, and reduced motion.
   - `alpha-cutout`: chroma-keyed stacked-alpha MP4 transparent playback across browsers including Safari.
   - `cursor-rig`: illustrated character head-turn cursor tracking via keyframes and image-to-video (no 3D mesh required).
   - `exploded-view`: interactive Three.js machine/product explainers with slider/scroll staging, x-ray shells, section cuts, and leader-line labels.
   - `render-reel`: added in `1.1.0`; short product reels cutting one model through studio/wireframe/point-cloud looks (`reel.js`, `study_reference.py`).
   - `motion-assets`: planning and cost-budgeting AI image/video assets before spending.
   - `site-check`: headless Chromium and WebKit (Safari) checks covering FPS, draw calls, triangles, blank WebGL canvas, overflow, reduced motion, and contact sheets.
   - `frame-capture`: virtual-clock frame-exact 60 fps MP4 capture and side-by-side comparison.

4. **Check routing overlap before installing sub-skills**:
   - Do not overwrite or shadow existing `jeo-skills` `threejs-*` skills or `3d-vibe-coding`. Keep `open-3d-skills` scoped to its 9 production workflows.
   - Confirm with the user before installing Playwright browsers, running local scripts from the upstream checkout, or spending API credits via `motion-assets`.

## Examples

- **Safe pinned-commit manual checkout and inspection**:
  ```bash
  git clone https://github.com/Moh4696/open-3d-skills.git open-3d-skills-src
  cd open-3d-skills-src
  git checkout abb53d2322de84e18c644c4fb43bbddd2cb6ca7e
  ls skills/
  ```
- **Inspect a single sub-skill locally before manual symlink/copy**:
  ```bash
  sed -n '1,40p' skills/render-reel/SKILL.md
  ```

## Best practices

- Never run unpinned remote installers or remote pipe-to-shell scripts.
- Pin commit `abb53d2322de84e18c644c4fb43bbddd2cb6ca7e` and verify `references/source.json` digests before copying any upstream sub-skill.
- Install `requirements.txt` inside a project `.venv` and confirm before installing Playwright browser binaries.
- Prefer `threejs-fundamentals` / `threejs-shaders` for core Three.js API questions and `3d-vibe-coding` for asset creation/retopology handbooks.

## References

- [references/upstream.md](references/upstream.md) — verified 9 sub-skills table, security rules, Python dependencies, and routing boundaries.
- [references/source.json](references/source.json) — pinned commit `abb53d2322de84e18c644c4fb43bbddd2cb6ca7e`, `MIT`, and 8 verified SHA-256 digests.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — 4 authored security, 9-sub-skill, routing-boundary, and pinned-checkout eval scenarios.
