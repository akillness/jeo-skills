# Upstream Provenance: `Moh4696/open-3d-skills`

- **Repository**: <https://github.com/Moh4696/open-3d-skills>
- **Branch**: `main`
- **Pinned Commit**: `abb53d2322de84e18c644c4fb43bbddd2cb6ca7e` (`2026-11-30T17:25:49Z`)
- **Manifest Version**: `1.1.0` (unreleased in `CHANGELOG.md` after `1.0.0`)
- **Pinned At**: `2026-12-30`
- **Verified License**: `MIT` (`LICENSE`)

## Security Rule (Safe Pinned-Commit Workflow Only)

- Upstream `install.sh` advertises a remote pipe-to-shell installation command and pulls unpinned `main` when invoked outside a clone. That remote pipe-to-shell workflow is **strictly prohibited and excluded** from this skill.
- Safe operator path: `git clone`, `git checkout abb53d2322de84e18c644c4fb43bbddd2cb6ca7e`, inspect files in `skills/<name>/`, and selectively copy or symlink only reviewed sub-skills.
- If inspecting upstream `install.sh` locally from a verified clone, review it completely first before running `./install.sh --list` or `--dir <path>`.

## All 9 Verified Sub-Skills (`skills/`)

Note: the GitHub repository description still reads "Eight", while `skills/`, `CHANGELOG.md`, `gemini-extension.json`, and `.claude-plugin/marketplace.json` ship 9 sub-skills:

1. `threejs-scene` — procedural code-built Three.js scenes, shadows, sky/sun, quality tiers
2. `scroll-film` — scroll-scrubbed film sections with holds, mobile budgets, reduced motion
3. `alpha-cutout` — chroma-keyed stacked-alpha MP4 transparent playback (including Safari)
4. `cursor-rig` — painted/illustrated character head-turn cursor tracking (no 3D mesh)
5. `exploded-view` — interactive Three.js machine/product explainers with x-ray and section cuts
6. `render-reel` — new in `1.1.0`; short product reels (`reel.js`, `study_reference.py`)
7. `motion-assets` — planning and cost-budgeting AI image/video motion assets
8. `site-check` — headless Chromium + WebKit WebGL/animation verification and contact sheets
9. `frame-capture` — virtual-clock frame-exact 60 fps MP4 recording and comparisons

## Optional Python Dependencies (`requirements.txt`)

- `playwright`, `pillow>=10`, `numpy>=1.24`, `opencv-python-headless>=4.8` (plus `ffmpeg` binary for MP4 video workflows).

## Routing Boundaries

- Core Three.js API, materials, shaders, loaders, post-processing -> `threejs-fundamentals`, `threejs-materials`, `threejs-shaders`, `threejs-loaders`, `threejs-postprocessing`
- 386-page 3D asset handbook (image-to-3D, retopology, decimation, rigging) -> `3d-vibe-coding`
- Engineering-blueprint interactive explainers (`Moh4696/inkworks-skill`) -> `inkworks`
- React/GSAP scroll choreography -> `scroll-craft` / `cinematic-scroll-storytelling`
