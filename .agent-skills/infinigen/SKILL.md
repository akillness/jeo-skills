---
name: infinigen
description: >
  Operate princeton-vl/infinigen (2.0.0a5, BSD-3-Clause), a Blender-based (bpy==4.2.0, Python
  3.11) procedural generator for photorealistic nature worlds, indoor rooms, and articulated
  robotics simulation assets. Use when choosing Infinigen 2.0 (infinigen2 CLI) vs legacy 1.0
  (infinigen_examples and datagen SLURM pipelines), planning large RAM/disk/CPU/CUDA builds
  (16 GB RAM and ~10 min for a single Hello World scene), or using
  INFINIGEN_MINIMAL_INSTALL=True to skip native C++/terrain compilation. Do not use for
  interactive Blender AI control (blender-mcp, rust-blender-mcp), Blender AI texture generation
  (dream-textures), Godot terrain (terrain3d), or production path tracing (openmoonray).
  Triggers on: infinigen, princeton-vl/infinigen, infinigen2, procedural 3D worlds,
  Infinigen-Indoors, synthetic CV training data Blender.
allowed-tools: Read Glob Grep Bash
compatibility: Python ==3.11.*, bpy==4.2.0, large RAM/disk (~16 GB RAM per single Hello World scene); full terrain/GT needs CMake, C++ compiler, OpenMPI, OpenGL deps; Terrain CUDA is Linux x86_64 only. Preflight runs offline in Python 3.10+.
license: BSD-3-Clause
metadata:
  version: "1.0.0"
  source: https://github.com/princeton-vl/infinigen
  upstream_commit: 3a33ea7191a9cece395eb572ee6136643b3c2a80
  release_tag: "2.0.0a5"
  pinned_at: "2026-12-30"
---
# Infinigen (`princeton-vl/infinigen`)

Source-pinned operator guide for [`princeton-vl/infinigen`](https://github.com/princeton-vl/infinigen) tag `2.0.0a5` (commit `3a33ea7191a9cece395eb572ee6136643b3c2a80`, `BSD-3-Clause`). Procedural 3D scene and articulated simulation asset generator built on Blender (`bpy==4.2.0`, `requires-python = "==3.11.*"`). Zero upstream source files, binaries, assets, or datasets are vendored in `jeo-skills`.

## When to use this skill

- Generate photorealistic synthetic 3D scenes, indoor rooms, or articulated simulation assets for computer vision and robotics research.
- Choose between **Infinigen 2.0** (preview `procfunc`-based API, `infinigen` / `infinigen2` CLI) and **Infinigen 1.0** (full nature, indoors, terrain, and SLURM datagen pipelines).
- Plan hardware capacity, disk budgets, Docker runs, and native C++/OpenGL dependency builds before committing to a full installation.
- Run minimal object/indoor-only installs (`INFINIGEN_MINIMAL_INSTALL=True`) without compiling C++ terrain extensions.
- **Sibling Routing**:
  - Interactive Blender scene manipulation over MCP: `blender-mcp` / `rust-blender-mcp`
  - AI texture generation inside Blender: `dream-textures`
  - Real-time Godot terrain plugin: `terrain3d`
  - Production offline path tracing: `openmoonray`

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/infinigen` (on macOS use `/private/tmp`) to verify the 8 pinned SHA-256 digests in `references/source.json`. Tool discovery is offline and sets `runtime_verified: false`.

2. **Check honest resource, platform, and build requirements first**:
   - **Memory & runtime**: `docs/source/HelloWorld.md` documents approximately **10 minutes and 16 GB of memory** for a single Hello World scene on an M1 Mac or Linux desktop; single `HelloRoom` indoor rooms take ~8–13 minutes CPU runtime even with `fast_solve.gin` and terrain disabled.
   - **Disk & scale**: multi-scene dataset generation with ground-truth renders consumes tens to hundreds of GB depending on resolution and frame counts.
   - **Platform matrix (`docs/source/Installation.md`)**:
     - **Linux x86_64**: Minimal, Terrain (CPU and CUDA), OpenGL GT, Fluid Simulation supported.
     - **macOS ARM / x86_64**: Minimal, Terrain (CPU), OpenGL GT supported; **no Terrain CUDA**; Fluid Simulation experimental.
     - **Windows native**: experimental for Minimal only; Terrain, OpenGL GT, and Fluid Simulation are unsupported (use Linux or Docker/WSL2).
   - **Determinism caveat**: upstream warns of cross-platform reproducibility differences in scene arrangement, runtime, and memory.

3. **Choose the right installation mode (Python `==3.11.*`)**:
   - **Infinigen 2.0 (preview, indoor subset)**: install `uv` via a trusted package manager (such as Homebrew or pipx; avoid remote pipe-to-shell installers), then run `uv venv --python 3.11 && uv pip install infinigen`. Entry points: `infinigen` and `infinigen2` (`infinigen2 --list`, `infinigen2 --list Scene`).
   - **Minimal install (skips C++/terrain builds)**: `INFINIGEN_MINIMAL_INSTALL=True uv pip install -e .` (suitable for single objects or Infinigen-Indoors without terrain/OpenGL GT).
   - **Infinigen 1.0 (legacy nature, indoors, articulated sim, SLURM)**: requires `git clone --recurse-submodules`, system build deps (`cmake`, `g++`/`llvm`, `open-mpi`, `libomp`, `glm`, `glew`, `zlib`, `libgles2-mesa-dev`/`glfw3`), and **`pip` (not `uv`)** with optional extras such as `.[infinigen1,terrain,vis,physics,sim]`. Native `Makefile` targets: `make terrain`, `make customgt`, `make flip_fluids`.
   - **Blender UI mode**: when installed into Blender's bundled Python instead of system Python, invoke modules via `python -m infinigen.launch_blender -m <MODULEPATH> -- <ARGUMENTS>`.

4. **Use Docker when host dependencies conflict**:
   - `make docker-build` (CPU) or `make docker-build-cuda` (`nvidia/cuda:12.0.0-devel-ubuntu22.04`).
   - `make docker-run-no-gpu-opengl` avoids GPU passthrough and X11/OpenGL setup (`make docker-setup`).

5. **Confirm before starting long builds, large installs, or batch dataset jobs**:
   - Installing `bpy`, CUDA/C++ toolchains, Docker images, or launching multi-scene `infinigen.datagen.manage_jobs` batches consumes heavy disk, RAM, and CPU/GPU time.

## Examples

- **Minimal local source install (no C++/terrain compile)**:
  ```bash
  uv venv --python 3.11
  INFINIGEN_MINIMAL_INSTALL=True uv pip install -e .
  ```
- **List Infinigen 2.0 scene generators**:
  ```bash
  infinigen2 --list Scene
  ```
- **Single-room indoor coarse pass (CPU, terrain disabled)**:
  ```bash
  python -m infinigen_examples.generate_indoors --seed 0 --task coarse \
    --output_folder outputs/indoors/coarse -g fast_solve.gin singleroom.gin \
    -p compose_indoors.terrain_enabled=False 'restrict_solving.restrict_parent_rooms=["DiningRoom"]'
  ```

## Best practices

- Start with `INFINIGEN_MINIMAL_INSTALL=True` or a single `fast_solve.gin` room before attempting full terrain, CUDA, or fluid simulation builds.
- Pin exact package versions when adopting Infinigen 2.0 (`2.0.0a5` preview; upstream warns interfaces may change before final `2.0.0`).
- Verify free disk space and >=16 GB RAM headroom before running `generate_nature` or `generate_indoors`.
- Keep generated outputs outside git repositories and monitor batch runs closely.

## References

- [references/upstream.md](references/upstream.md) — platform matrix, V1 vs V2 CLI/extras, resource caveats, Docker targets, and sibling routing.
- [references/source.json](references/source.json) — pinned `2.0.0a5` commit `3a33ea7191a9cece395eb572ee6136643b3c2a80`, `BSD-3-Clause`, and 8 verified SHA-256 digests.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — 4 authored resource-caveat, platform-matrix, V1-vs-V2, and sibling-routing eval scenarios.
