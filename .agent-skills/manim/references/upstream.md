# Manim Community Upstream Reference

- **Repository**: <https://github.com/ManimCommunity/manim>
- **Pinned Commit**: `637c86fd63af247eee6adde55fb9280a8e2ac422` (`2026-11-30`, ManimCE `v0.22.1`)
- **License**: `MIT` (`LICENSE` copyright 2018 3Blue1Brown LLC; `LICENSE.community` copyright 2024 the Manim Community Developers)
- **Primary Interface**: `cli`

## Installation & System Dependencies

- Python runtime: `>=3.11` (`pyproject.toml` supports Python 3.11–3.14; includes `av>=15.0`, `manimpango>=0.7.0,<1.0.0`, `cloup`, `isosurfaces`, `mapbox-earcut`).
- Install channels: `uv pip install manim` / `pip install manim`, or Docker image `manimcommunity/manim`.
- Native system libraries: Cairo (`pycairo`), Pango (`manimpango` / `pango`), and FFmpeg / PyAV.
- LaTeX toolchain (required for `MathTex` / `Tex`, optional for `Text` / geometric scenes): TeX Live (`texlive` / MacTeX / BasicTeX with `dvisvgm`, `amsmath`, `amssymb`, `standalone`) or MiKTeX.

## CLI Quality Flags & Core Patterns

| Flag | Output | Use Case |
|------|--------|----------|
| `-ql` | 480p, 15 fps | Fast iteration & layout checks |
| `-qm` | 720p, 30 fps | Mid-fidelity timing review |
| `-qh` | 1080p, 60 fps | Standard final render |
| `-qp` | 1440p, 60 fps | High-resolution master |
| `-qk` | 2160p (4K), 60 fps | Final 4K export |
| `-p` / `-s` | Preview / last frame PNG | Interactive check or static frame verification |
| `--format=webm` / `-t` | WebM / transparent alpha | Compositing into external editors or Remotion |

- **Core scene classes**: `Scene` (2D vector scenes), `MovingCameraScene` (pan/zoom `self.camera.frame`), `ThreeDScene` (3D surfaces, `set_camera_orientation`).
- **Animation primitives**: `MathTex` / `Tex`, `Transform` / `ReplacementTransform` / `TransformMatchingTex`, `ValueTracker` paired with `always_redraw(...)` or `.add_updater(...)`, and `self.add_sound()` for audio timing (or external muxing with FFmpeg).
- **Troubleshooting**:
  - `FileNotFoundError: latex` or `dvisvgm`: install TeX Live + `dvisvgm` (or fall back to Pango `Text()` / `MarkupText()` when equations are not needed).
  - `pycairo` / `manimpango` build errors: verify `pkg-config`, `cairo`, `pango`, `glib`, and headers are installed before installing wheels/source.
  - Stale cached SVGs or partial movie files after template/font changes: rerun with `--disable_caching` or inspect `media/Tex/` and `media/videos/`.

## Boundaries

- **ManimCE vs `3b1b/manim` (`manimgl`)**: Target `ManimCommunity/manim` (`from manim import *`, `manim -p -ql scene.py MyScene`) strictly; never mix `manimgl` APIs (`from manimlib import *`, `ShowCreation`, `manimgl` CLI flags) into ManimCE scenes.
- Route React/web UI, footage, captions, and SaaS/Lambda rendering to `remotion-best-practices`.
- Route TypeScript generator-based architecture diagrams and code-diff explainers to `motion-canvas`.
