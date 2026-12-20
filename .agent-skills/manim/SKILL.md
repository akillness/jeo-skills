---
name: manim
description: >
  Operate ManimCommunity/manim (ManimCE v0.22.1, MIT), the Python animation engine for programmatic mathematical, algorithm, and CS explainer videos. Use when authoring Scene/MovingCameraScene/ThreeDScene classes, LaTeX MathTex equations, Transform/ReplacementTransform/TransformMatchingTex morphs, ValueTracker plus always_redraw updaters, audio-synced narration, CLI quality renders (-ql/-qm/-qh/-qk, -p, -s), or troubleshooting LaTeX, dvisvgm, FFmpeg, pycairo, and Pango/manimpango dependencies. Do not confuse ManimCE with 3b1b/manim (manimgl), and do not use for React/HTML/footage video pipelines (route to remotion-best-practices) or TypeScript generator diagram/code explainers (route to motion-canvas). Triggers on: manim, manimce, manim community, mathtex, valuetracker, 3blue1brown style animation, math explainer video, python animation scene.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream ManimCE v0.22.1 requires Python >=3.11, Cairo (pycairo), Pango (manimpango), FFmpeg/PyAV, and optional LaTeX + dvisvgm for MathTex/Tex rendering.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/ManimCommunity/manim
  upstream_commit: 637c86fd63af247eee6adde55fb9280a8e2ac422
  pinned_at: "2026-12-20"
---
# Manim Community (`ManimCommunity/manim`)

Source-pinned operator guide for `ManimCommunity/manim` (`ManimCE v0.22.1`, `MIT`), covering programmatic math/algorithm/CS animation scenes, LaTeX/Cairo/Pango/FFmpeg triage, and offline manifest preflight checks.

## When to use this skill

- Operate ManimCommunity/manim (ManimCE v0.22.1, MIT), the Python animation engine for programmatic mathematical, algorithm, and CS explainer videos. Use when authoring Scene/MovingCameraScene/ThreeDScene classes, LaTeX MathTex equations, Transform/ReplacementTransform/TransformMatchingTex morphs, ValueTracker plus always_redraw updaters, audio-synced narration, CLI quality renders (-ql/-qm/-qh/-qk, -p, -s), or troubleshooting LaTeX, dvisvgm, FFmpeg, pycairo, and Pango/manimpango dependencies. Do not confuse ManimCE with 3b1b/manim (manimgl), and do not use for React/HTML/footage video pipelines (route to remotion-best-practices) or TypeScript generator diagram/code explainers (route to motion-canvas). Triggers on: manim, manimce, manim community, mathtex, valuetracker, 3blue1brown style animation, math explainer video, python animation scene.
- **License & Boundary**: `MIT` (`LICENSE` 3Blue1Brown LLC and `LICENSE.community` Manim Community Developers); keep zero upstream source or rendered media vendored in `jeo-skills`. Target **ManimCE only** (do not mix `3b1b/manim` / `manimgl` APIs or install guides); route React/web UI/footage/caption videos to `remotion-best-practices` and TypeScript generator diagram/code explainers to `motion-canvas`.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`** — check `python3`, `manim`, `ffmpeg`, `latex`, `dvisvgm`, `pkg-config`, and `git` availability before authoring TeX-dependent scenes or running installs.
2. **Confirm ManimCE vs `3b1b/manim` (`manimgl`) compatibility**: inspect imports (`from manim import *` vs `from manimlib import *`), CLI flags, and installed version (`manim --version`); never mix `manimgl` APIs such as `ShowCreation` into ManimCE (`Create`) scenes.
3. **Iterate fast at low quality before rendering masters**: draft and verify layout with `manim -p -ql scene.py SceneName` (480p15) or `-s` (last-frame PNG), inspect timing with `-qm` (720p30), and reserve `-qh` (1080p60), `-qp`, and `-qk` (4K60) for final approved outputs; use `--format=webm -t` when compositing transparent overlays.
4. **Author deterministic, readable scenes**: pick `Scene`, `MovingCameraScene`, or `ThreeDScene`; use `MathTex` with raw strings (`r"\frac{a}{b}"`), `Transform`/`ReplacementTransform`/`TransformMatchingTex` for smooth equation morphs, `ValueTracker` + `always_redraw` for continuous parametric motion, and `self.add_sound()` (or explicit FFmpeg muxing) for narration alignment.
5. **Troubleshoot native and TeX dependencies cleanly**: diagnose missing `latex`/`dvisvgm` (use `Text()`/`MarkupText()` when LaTeX is absent), `pycairo`/`manimpango` native library headers (`pkg-config`, Cairo, Pango, GLib), FFmpeg/PyAV codec issues, and stale SVG/partial-movie caches (`--disable_caching`).
6. **Gate installs and heavy renders**: obtain explicit user confirmation before `pip`/`uv`/`brew`/Docker installs, multi-gigabyte TeX Live installs, or long `-qh`/`-qk` batch render jobs.

## References

- [references/upstream.md](references/upstream.md) — pinned commit coordinates, dependency matrix, CLI quality flags, troubleshooting guide, and sibling boundaries.
- [references/source.json](references/source.json) — audited SHA-256 digests and GitHub blob URLs for selected upstream files.
- [evals/evals.json](evals/evals.json) — authored routing and safety scenarios (not executed runtime benchmarks).
- [scripts/preflight.py](scripts/preflight.py) — offline tool-discovery and selected-file pin checker.
