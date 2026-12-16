# Upstream Provenance: `cth9191/cpp-motion-guide`

- **Repository**: <https://github.com/cth9191/cpp-motion-guide>
- **Pinned Commit**: `59217c675c8528a8ebcd5c2c71b4d9f5f5cad00d` (`2026-12-16`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Repository: `git clone https://github.com/cth9191/cpp-motion-guide.git`
- macOS check & render (Metal or CPU fallback): `python3 mac_guide.py --check` / `python3 mac_guide.py alpine`
- Windows check & render (Direct3D 11): `python doctor.py` / `python guide.py alpine`
- Shot iteration & wireframe pass: `--new <name>`, `--info`, `--shot N`, `--pass wire`

## Key Architecture & Concepts

- **Local C++ Greybox Previs**: Compiles lightweight C++ scenes (`engine/scene.hpp`, `films/<name>/film.cpp`) into silent 1080p MP4 timing guides (`renders/<film>/<film>-guide.mp4`) locally with zero API keys or video credits.
- **Five-Step Workflow (`WORKFLOW.md`)**: Whole-frame shot list (exact 24 fps frame counts) -> greybox blocking & single-shot inspection -> independent appearance/look stills -> motion-reference + stills handoff (`WHITEOUT.md`).
- **License & Execution Boundary**: `MIT`; keep zero upstream C++ engine/scene source vendored in `jeo-skills`, ask before installing compilers/FFmpeg, and stop before any paid cloud video generation.
- **Boundaries**: Route browser/WebGL previs to `video-motion-previs` or `threejs`, and Muse prompt catalog lookup to `awesome-muse-prompts`.
