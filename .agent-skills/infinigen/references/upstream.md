# Upstream Provenance: `princeton-vl/infinigen`

- **Repository**: <https://github.com/princeton-vl/infinigen>
- **Homepage / Docs**: <https://infinigen.org> / <https://infinigen.cs.princeton.edu/docs/latest/index.html>
- **Branch**: `main`
- **Pinned Commit**: `3a33ea7191a9cece395eb572ee6136643b3c2a80` (`2026-12-09T18:07:43Z`)
- **Latest Release Tag**: `2.0.0a5`
- **Pinned At**: `2026-12-30`
- **Verified License**: `BSD-3-Clause` (`LICENSE`)

## Runtime & Resource Requirements

- Python: `requires-python = "==3.11.*"`, core dependency `bpy==4.2.0`.
- Single Hello World nature scene (`docs/source/HelloWorld.md`): ~10 minutes and **~16 GB RAM** on M1 Mac or Linux desktop.
- Single indoor rooms (`docs/source/HelloRoom.md` with `fast_solve.gin` and terrain disabled): ~8–13 min CPU runtime.
- Full multi-scene dataset runs require substantial disk space (tens to hundreds of GB depending on resolution and frame counts).
- Upstream known issue: cross-platform non-reproducibility can change scene layouts, runtime, and memory usage.

## Platform Feature Matrix (`docs/source/Installation.md`)

| Feature Set | Linux x86_64 | Mac x86_64 / ARM | Windows x86_64 | Windows WSL2 |
|---|---|---|---|---|
| Minimal Install (objects & materials) | yes | yes | experimental | experimental |
| Terrain (CPU) | yes | yes | no | experimental |
| Terrain (CUDA) | yes | no | no | experimental |
| OpenGL Annotations | yes | yes | no | experimental |
| Fluid Simulation | yes | experimental | no | experimental |

## V2 vs V1 & Optional Extras (`pyproject.toml`, `docs/source/cli.md`)

- **Infinigen 2.0 (preview)**: built on `procfunc`; limited indoor subset; CLI scripts `infinigen` and `infinigen2` (`infinigen2 --list Scene`).
- **Infinigen 1.0 (legacy)**: nature/indoors/articulated sim/SLURM; requires `--recurse-submodules`, native build tools, and `pip` (not `uv`). Entry points include `infinigen_examples.generate_nature`, `infinigen_examples.generate_indoors`, `infinigen.datagen.manage_jobs`, and `infinigen.launch_blender`.
- Optional extras: `terrain`, `vis`, `test`, `dev`, `physics` (`coacd`, `fast-simplification`, `newton[sim]`), `sim` (`mujoco`), `wandb`, `infinigen1`.
- Makefile targets: `make terrain`, `make customgt`, `make flip_fluids`, `make docker-build`, `make docker-build-cuda`, `make docker-run-no-gpu-opengl`.

## Security Audit Notes

- Read-only inspection via GitHub API at pinned commit `3a33ea7191a9cece395eb572ee6136643b3c2a80`.
- Upstream `docs/source/Infinigen2.md` suggests a remote pipe-to-shell installer for `uv`; that command is intentionally omitted here — install `uv` via Homebrew or pipx instead.
- Zero upstream source code, binaries, or datasets vendored into `jeo-skills`.

## Sibling Routing

- Interactive Blender MCP control -> `blender-mcp` / `rust-blender-mcp`
- Blender AI texture generation -> `dream-textures`
- Godot real-time terrain -> `terrain3d`
- Offline production path tracing -> `openmoonray`
