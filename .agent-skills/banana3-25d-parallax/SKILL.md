---
name: banana3-25d-parallax
description: >
  Operate maobao-ai/banana3-25d-parallax, the MIT workflow turning one flat image into a 60fps 2.5D parallax MP4 reel via Nano Banana 3 native 4-channel RGBA depth-layer decomposition (3-6 layers, max 3 concurrent calls per batch) and isolated YYYYMMDD_HHMMSS workspaces. Use when splitting one illustration into RGBA parallax planes, archiving prompts.md/prompts.json, or rendering OpenCV+FFmpeg perspective motion reels. Do not use for 47-part Live2D rigging (route to langcore-live2d-studio), interactive Three.js web scenes (route to threejs-cinematic-scenes), or Blender Cycles code reconstruction (route to unrender). Triggers on: banana3-25d-parallax, 2.5d parallax reel, nano banana 3 rgba layers, parallax mp4.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream uses Python 3.10+, pillow, numpy, opencv-python, FFmpeg, and Nano Banana 3 image generation.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/maobao-ai/banana3-25d-parallax
  upstream_commit: 99b63f38c471f8da32fd140ee01036c31a0a2b57
  pinned_at: "2026-12-11"
---
# Banana 3 2.5D Parallax (`maobao-ai/banana3-25d-parallax`)

Source-pinned operator guide for `maobao-ai/banana3-25d-parallax` (`MIT`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate maobao-ai/banana3-25d-parallax, the MIT workflow turning one flat image into a 60fps 2.5D parallax MP4 reel via Nano Banana 3 native 4-channel RGBA depth-layer decomposition (3-6 layers, max 3 concurrent calls per batch) and isolated YYYYMMDD_HHMMSS workspaces. Use when splitting one illustration into RGBA parallax planes, archiving prompts.md/prompts.json, or rendering OpenCV+FFmpeg perspective motion reels. Do not use for 47-part Live2D rigging (route to langcore-live2d-studio), interactive Three.js web scenes (route to threejs-cinematic-scenes), or Blender Cycles code reconstruction (route to unrender). Triggers on: banana3-25d-parallax, 2.5d parallax reel, nano banana 3 rgba layers, parallax mp4.
- **Boundary**: Gate Nano Banana 3 image-generation batches, `pip install`, and FFmpeg video renders with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Inspect Python (`pillow`, `numpy`, `opencv-python`) and `ffmpeg` availability before running decomposition or render scripts**
3. **Create an isolated `YYYYMMDD_HHMMSS` working directory and analyze 3-6 depth planes, occlusion order, and border/reflection pitfalls**
4. **Persist full decomposition prompts in `prompts.md` and `prompts.json` before invoking Nano Banana 3 in batches of at most 3 concurrent calls**
5. **Verify RGBA alpha transparency, canvas alignment, and composite QA before rendering 60fps `low`/`medium`/`high` perspective MP4 reels**
6. **Gate image-generation API batches, dependency installs, and FFmpeg exports with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
