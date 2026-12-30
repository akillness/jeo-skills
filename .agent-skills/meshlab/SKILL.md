---
name: meshlab
description: >
  Operate cnr-isti-vclab/meshlab (MeshLab-2025.07, GPL-3.0), the open-source C++/Qt desktop
  mesh-processing system built on VCGlib for inspecting, cleaning, repairing, aligning,
  remeshing, reconstructing, and converting large unstructured 3D triangular meshes. Use when
  triaging 3D scan cleanup, screened Poisson or alpha-wrap reconstruction, decimation, boolean
  ops, ICP alignment, glTF/3MF/E57/COLLADA I/O, or building MeshLab from source with Qt 5.15,
  CMake, and Ninja. Do not use for MIT runtime vertex-cache/LOD optimization (meshoptimizer),
  skeletal rigging (mesh2motion), or Blender modeling/retopology (blender-skills,
  3d-vibe-coding). Triggers on: meshlab, cnr-isti-vclab/meshlab, VCGlib, MeshLab-2025.07,
  screened Poisson reconstruction, mesh repair cleanup, 3D scan decimation.
allowed-tools: Read Glob Grep Bash
compatibility: Prebuilt 64-bit binaries on macOS, Windows, Linux; source builds require Qt 5.15, CMake, C++ compiler (gcc/clang/msvc), Ninja (required on Windows). Preflight runs offline in Python 3.10+.
license: GPL-3.0
metadata:
  version: "1.0.0"
  source: https://github.com/cnr-isti-vclab/meshlab
  upstream_commit: 71e7b0b53cd98f520f84cb17b31bac6f1ef947cc
  release_tag: "MeshLab-2025.07"
  pinned_at: "2026-12-30"
---
# MeshLab (`cnr-isti-vclab/meshlab`)

Source-pinned operator guide for [`cnr-isti-vclab/meshlab`](https://github.com/cnr-isti-vclab/meshlab) release `MeshLab-2025.07` (commit `71e7b0b53cd98f520f84cb17b31bac6f1ef947cc`, `GPL-3.0`). Desktop 3D triangular mesh processing, repair, reconstruction, alignment, and format conversion powered by VCGlib (`src/vcglib`). Zero upstream source files, binaries, meshes, or textures are vendored in `jeo-skills`.

## When to use this skill

- Clean, heal, inspect, align, decimate, remesh, or convert unstructured 3D triangular meshes and 3D scans in MeshLab.
- Select built-in plugin workflows (`filter_clean`, `filter_meshing`, `filter_trioptimize`, `filter_screened_poisson`, `filter_mesh_alpha_wrap`, `filter_mesh_booleans`, `filter_icp`, `filter_parametrization`, `filter_texture_defragmentation`, `io_gltf`, `io_3mf`, `io_e57`).
- Build MeshLab `2025.07` from source on 64-bit Linux, macOS, or Windows with Qt `5.15` and CMake/Ninja.
- Evaluate `GPL-3.0` copyleft boundaries before integrating mesh processing into a proprietary product pipeline.
- **Sibling Routing**:
  - Permissive `MIT` runtime vertex-cache/LOD mesh optimization library: `meshoptimizer`
  - Browser GLB rigging and animation assignment: `mesh2motion`
  - Blender modeling, UV, and retopology workflows: `blender-skills` / `3d-vibe-coding`

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/meshlab` (on macOS use `/private/tmp`) to verify the 7 pinned SHA-256 digests in `references/source.json`. Tool discovery is offline and sets `runtime_verified: false`.

2. **Choose prebuilt release vs source build**:
   - For standard mesh cleanup/conversion, install the prebuilt 64-bit binary for macOS, Windows, or Linux from GitHub Releases (`MeshLab-2025.07`).
   - Upstream branch policy: `main` holds the latest release (`2025.07`) plus post-release bugfixes; `devel` receives upcoming features.

3. **Build from source when custom plugins or patches are needed (`src/README.md`)**:
   - Prerequisites: 64-bit OS, Qt `5.15`, CMake, and `gcc`/`clang`/`msvc` (Ninja required on Windows).
   - Clone recursively so the `src/vcglib` submodule is present, then configure and build with CMake/Ninja.
   - Note: CMake automatically downloads missing external plugin dependencies during configuration (`src/external/`).

4. **Check verified plugin categories and platform caveats**:
   - Cleaning and repair: `filter_clean`, `filter_trioptimize`, `filter_mesh_alpha_wrap`, `filter_screened_poisson`, `filter_mls`, `filter_plymc`, `filter_mesh_booleans`.
   - Alignment and parametrization: `edit_align`, `filter_icp`, `filter_isoparametrization`, `filter_parametrization`, `filter_texture`, `filter_texture_defragmentation`.
   - I/O plugins: `io_base`, `io_gltf`, `io_3mf`, `io_collada`, `io_e57`, `io_3ds`, `io_ctm`, `io_x3d`, `io_pdb`, `io_txt`.
   - Linux caveat (`docs/known_issues.md`): Intel iris driver right-click crashes are an upstream Mesa/driver issue, not a MeshLab bug.

5. **Respect `GPL-3.0` boundaries and confirm before network builds**:
   - Do not embed `GPL-3.0` MeshLab/VCGlib code into closed-source runtimes; run MeshLab as a standalone desktop/CLI preprocessing step (or evaluate `meshoptimizer` for `MIT` runtime optimization).
   - Confirm before executing `scripts/*/0_setup_env.sh` because they invoke `apt-get`, `brew`, or `choco`.

## Examples

- **Clone recursively and build with Ninja**:
  ```bash
  git clone --recursive https://github.com/cnr-isti-vclab/meshlab.git
  mkdir -p meshlab/build && cd meshlab/build
  cmake -GNinja ..
  ninja
  ```
- **Verify a local checkout against the pinned manifest**:
  ```bash
  python3 scripts/preflight.py --repo /private/tmp/meshlab --json
  ```

## Best practices

- Keep a backup of the raw scan before running destructive Poisson reconstruction, boolean, or decimation passes.
- Export cleaned meshes to `glTF`/`GLB` (`io_gltf`) before handing them off to `mesh2motion`, `filament`, or Three.js.
- Remember `src/vcglib` is a submodule; plain non-recursive clones fail to build.
- Avoid running platform `0_setup_env.sh` scripts blindly on managed workstations without reviewing installed packages first.

## References

- [references/upstream.md](references/upstream.md) — version/branch policy, verified plugin list, build prerequisites, and `GPL-3.0` notes.
- [references/source.json](references/source.json) — pinned `MeshLab-2025.07` commit `71e7b0b53cd98f520f84cb17b31bac6f1ef947cc`, `GPL-3.0`, and 7 verified SHA-256 digests.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — 4 authored plugin, build, license, and sibling-routing eval scenarios.
