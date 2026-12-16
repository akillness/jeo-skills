---
name: cpp-motion-guide
description: >
  Operate cth9191/cpp-motion-guide (MIT), a local C++ 3D motion-guide previsualization starter for macOS (Metal/CPU via `mac_guide.py`) and Windows (Direct3D 11 via `guide.py` / `doctor.py`) that compiles shot-list greybox scenes (`films/<name>/film.cpp`) into silent 1080p MP4 timing references (shaded or `--pass wire`) before spending AI video credits, bundled with the `alpine` and `starter` scenes and `WHITEOUT.md` / `WORKFLOW.md` prompt templates. Use when planning exact whole-frame shot lists, blocking 3D camera moves and lenses locally, or previewing cuts (`--shot N`, `--info`, `--pass wire`). Do not use for Three.js browser scenes (route to threejs or video-motion-previs) or Muse prompt lookup (route to awesome-muse-prompts). Triggers on: cpp-motion-guide, mac_guide.py, whiteout prompts, c++ motion guide, ai video camera previs.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream targets macOS Apple Silicon/Intel (Metal or CPU fallback via `python3 mac_guide.py`) and Windows x64 (Direct3D 11 via `python guide.py` and `doctor.py`) with C++ compiler and FFmpeg.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/cth9191/cpp-motion-guide
  upstream_commit: 59217c675c8528a8ebcd5c2c71b4d9f5f5cad00d
  pinned_at: "2026-12-16"
---
# C++ Motion Guide (`cth9191/cpp-motion-guide`)

Source-pinned operator guide for `cth9191/cpp-motion-guide` (`MIT`), providing verified 5-step shot-list-to-1080p-MP4 previsualization workflows, local toolchain checks, and offline manifest preflight checks.

## When to use this skill

- Operate cth9191/cpp-motion-guide (MIT), a local C++ 3D motion-guide previsualization starter for macOS (Metal/CPU via `mac_guide.py`) and Windows (Direct3D 11 via `guide.py` / `doctor.py`) that compiles shot-list greybox scenes (`films/<name>/film.cpp`) into silent 1080p MP4 timing references (shaded or `--pass wire`) before spending AI video credits, bundled with the `alpine` and `starter` scenes and `WHITEOUT.md` / `WORKFLOW.md` prompt templates. Use when planning exact whole-frame shot lists, blocking 3D camera moves and lenses locally, or previewing cuts (`--shot N`, `--info`, `--pass wire`). Do not use for Three.js browser scenes (route to threejs or video-motion-previs) or Muse prompt lookup (route to awesome-muse-prompts). Triggers on: cpp-motion-guide, mac_guide.py, whiteout prompts, c++ motion guide, ai video camera previs.
- **License & Boundary**: `MIT`; keep zero upstream C++ engine code, scenes, or rendered binaries vendored in `jeo-skills`. Keep all previsualization local and free (`no API key, subscription or credits`), and stop before any paid cloud video generation unless explicitly approved by the user.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Detect the host OS and run the upstream read-only environment check (`python3 mac_guide.py --check` on macOS Metal/CPU, or `python doctor.py` on Windows Direct3D 11) before installing any missing compiler or FFmpeg dependencies**
3. **Draft and approve a whole-frame shot list first (e.g., 24 fps exact frame sums, camera position, lens in mm, camera movement, subject scale, and reveal timing per `WORKFLOW.md`) before editing C++ scene code**
4. **Scaffold a dedicated lowercase film folder via `--new` (leaving `films/alpine` and `films/starter` intact), inspect timing with `--info`, iterate on the hardest cut via `--shot N`, and render the full silent 1080p MP4 (optionally `--pass wire` to inspect geometry)**
5. **Inspect the start, middle, and end frames of each shot plus both sides of every cut in the rendered MP4, and keep look/appearance reference image prompts cleanly separated from the greybox motion guide (`WORKFLOW.md` / `WHITEOUT.md`)**
6. **Gate `git clone`, toolchain/FFmpeg installs, local C++ compilation/MP4 renders, and any downstream paid cloud video-model jobs with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
