---
name: banana3-3d-poster
description: >
  Operate maobao-ai/banana3-3d-poster, the MIT workflow turning one flat portrait or product photo into a 60fps commercial 3D spatial typography motion poster via Nano Banana 3 native RGBA layer decomposition (max 3 concurrent calls) and HyperFrames 3D multi-plate rendering with selling-point 5-dimension copy/art direction and 50 curated commercial fonts. Use when building 3D magazine covers, text-behind-subject posters, or luxury e-commerce motion ads from a single image. Do not use for general 2.5D depth reels without typography plates (route to banana3-25d-parallax), 47-part Live2D rigging (route to langcore-live2d-studio), or photo-to-Blender synthesis (route to unrender). Triggers on: banana3-3d-poster, 3d spatial typography, text behind subject poster, hyperframes poster, 3d motion poster.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream uses Python, requirements.txt, Nano Banana 3 RGBA decomposition, HyperFrames 3D multi-plate rendering, and FFmpeg.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/maobao-ai/banana3-3d-poster
  upstream_commit: 1985cb27f5a306351f27be22b8b3b25a1000e083
  pinned_at: "2026-12-13"
---
# Banana 3 3D Poster (`maobao-ai/banana3-3d-poster`)

Source-pinned operator guide for `maobao-ai/banana3-3d-poster` (`MIT`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate maobao-ai/banana3-3d-poster, the MIT workflow turning one flat portrait or product photo into a 60fps commercial 3D spatial typography motion poster via Nano Banana 3 native RGBA layer decomposition (max 3 concurrent calls) and HyperFrames 3D multi-plate rendering with selling-point 5-dimension copy/art direction and 50 curated commercial fonts. Use when building 3D magazine covers, text-behind-subject posters, or luxury e-commerce motion ads from a single image. Do not use for general 2.5D depth reels without typography plates (route to banana3-25d-parallax), 47-part Live2D rigging (route to langcore-live2d-studio), or photo-to-Blender synthesis (route to unrender). Triggers on: banana3-3d-poster, 3d spatial typography, text behind subject poster, hyperframes poster, 3d motion poster.
- **Boundary**: Gate Nano Banana 3 RGBA generation batches (max 3 concurrent), `pip install`, font/asset downloads, and HyperFrames/FFmpeg video exports with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Inspect Python (`requirements.txt`), `ffmpeg`, and commercial font/HyperFrames prerequisites before running scripts**
3. **Analyze subject silhouette and selling-point 5-dimension copy & art direction (content, font selection, silhouette layout, material styling, Z-layer placement)**
4. **Decompose depth plates via Nano Banana 3 in batches capped at <= 3 concurrent calls while preserving zero face/product drift**
5. **Configure front/mid/back Z-layers (`text-behind-subject` and multi-plate camera parallax) across widescreen/vertical/fullbleed stages**
6. **Gate Nano Banana 3 image-generation batches, `pip install`, and 60fps HyperFrames/FFmpeg MP4 renders with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
