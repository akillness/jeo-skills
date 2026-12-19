---
name: pixelcore
description: >
  Operate xikhar/pixelcore, a procedural pixel-art skill and bundled zero-dependency WebGL2 + Web Audio engine (146 plain ES modules) for building lit, layered pixel-art games, seamless loops, films, stills, posters, animated characters, and UI screens without sprite sheets. Use when generating a project via scripts/new-project (--kind still|loop|film|game|character|ui --size WxH), planning from references with refkit, tuning deferred 2D lighting/materials via paintSurface(shape, form, material), running clocked look rounds (round / shot / rigid / look / node-run), or exporting single-file HTML and MP4/GIF loops. Do not use for snapping blurry AI raster images into discrete pixel grids (route to mono-pix or sprite-gen). Triggers on: pixelcore, procedural pixel art webgl2, lit pixel art game, pixel art loop gif, paintSurface pixelcore.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream runs in Node.js with ES modules, WebGL2 browser/headless Chrome harness, and optional ffmpeg for MP4/GIF recording.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/xikhar/pixelcore
  upstream_commit: d6ed15e496217985402e6ef0f6c37bb6d35d7b42
  pinned_at: "2026-12-10"
---
# Pixelcore (`xikhar/pixelcore`)

Source-pinned operator guide for `xikhar/pixelcore` (MIT), providing verified workflows for procedural WebGL2 lit pixel art, Node look-round/capture tooling, and offline manifest preflight checks.

## When to use this skill

- Operate xikhar/pixelcore, a procedural pixel-art skill and bundled zero-dependency WebGL2 + Web Audio engine (146 plain ES modules) for building lit, layered pixel-art games, seamless loops, films, stills, posters, animated characters, and UI screens without sprite sheets. Use when generating a project via scripts/new-project (--kind still|loop|film|game|character|ui --size WxH), planning from references with refkit, tuning deferred 2D lighting/materials via paintSurface(shape, form, material), running clocked look rounds (round / shot / rigid / look / node-run), or exporting single-file HTML and MP4/GIF loops. Do not use for snapping blurry AI raster images into discrete pixel grids (route to mono-pix or sprite-gen). Triggers on: pixelcore, procedural pixel art webgl2, lit pixel art game, pixel art loop gif, paintSurface pixelcore.
- Boundary: Gate upstream `npx skills add xikhar/pixelcore` installs, local preview servers (`serve`), headless Chrome harness runs, and `ffmpeg` MP4/GIF recordings (`record`) with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Verify Node.js, headless Chrome/Chromium, and `ffmpeg` availability before installing or cloning `xikhar/pixelcore`**
3. **Scaffold a new deliverable using `scripts/new-project` with `--kind <still|loop|film|game|character|ui>` and explicit `--size WxH`, consulting `scripts/ref --route <kind>` for only the relevant reference sections**
4. **Build scenes procedurally with depth planes, `paintSurface(shape, form, material)`, deferred 2D key/lamp/shadow/bounce/bloom lighting, palette snap, and motion operators instead of static sprite sheets**
5. **Verify visual quality and motion deterministically using `refkit`, `round`, `shot --strict`, `look`, `rigid`, and `node-run --hold right --trace <n>` before `build-single` or `record --pix-fmt yuv444p`**
6. **Gate `npx skills add xikhar/pixelcore`, local preview servers, headless Chrome runs, and MP4/GIF encodes with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Curated pixel-art palettes and credit gate: [references/curated-palettes.md](references/curated-palettes.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
