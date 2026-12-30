---
name: openmoonray
description: >
  Operate OpenMoonRay/openmoonray (v2026.51.0, Apache-2.0), the Academy Software Foundation
  production path-tracing renderer developed at DreamWorks with CPU and hybrid XPU rendering,
  the hdMoonray USD Hydra delegate, .rdla scenes, and Arras distributed rendering. Use when
  planning heavy CMake superbuilds into MOONRAY_WORK_ROOT (requiring git submodules and Git
  LFS), configuring Rocky Linux 9 or Apple silicon macOS profiles (requiring full Xcode.app
  and MetalToolchain on macOS 26), or running smoke-test.sh, moonray, and usdrecord. Do not
  use for real-time PBR engines (filament), browser Gaussian splatting (spark), or Blender
  procedural world generation (infinigen). Triggers on: openmoonray, MoonRay, hdMoonray,
  MOONRAY_WORK_ROOT, macos-vfx2026, rocky9-vfx2026, ASWF path tracer, .rdla renderer.
allowed-tools: Read Glob Grep Bash
compatibility: Heavy CMake superbuild requiring git submodules + Git LFS, large disk/RAM. macOS 14+ Apple silicon needs full Xcode.app (MetalToolchain on macOS 26) and CMake >=3.24; Rocky Linux 9 uses GCC 11/14. Preflight runs offline in Python 3.10+.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/OpenMoonRay/openmoonray
  upstream_commit: 4d9c3df7ef165d6251f52465ca39df384828fb82
  release_tag: "v2026.51.0"
  pinned_at: "2026-12-30"
---
# OpenMoonRay (`OpenMoonRay/openmoonray`)

Source-pinned operator guide for [`OpenMoonRay/openmoonray`](https://github.com/OpenMoonRay/openmoonray) release `v2026.51.0` (commit `4d9c3df7ef165d6251f52465ca39df384828fb82`, `Apache-2.0`). ASWF production path-tracing renderer supporting CPU and hybrid XPU execution, `.rdla` scenes, and the `hdMoonray` USD Hydra delegate. Zero upstream source files, binaries, submodules, or LFS test renders are vendored in `jeo-skills`.

## When to use this skill

- Build or run DreamWorks/ASWF MoonRay (`moonray`, `hdMoonray` via `usdrecord`) using the CMake superbuild and VFX Reference Platform presets.
- Prepare **macOS (Apple silicon, macOS 14+)** standalone or Houdini 21 builds with automatic Metal XPU support.
- Prepare **Rocky Linux 9 (x86_64)** CPU, CUDA/OptiX XPU, or experimental Houdini 21 builds.
- Debug common environment traps (`MOONRAY_WORK_ROOT`, missing submodules/Git LFS, inherited `DYLD_LIBRARY_PATH`, Keychain CA certs, system `tbb-devel` conflicts).
- **Sibling Routing**:
  - Real-time cross-platform PBR engine (mobile/desktop/WASM): `filament`
  - Browser 3D Gaussian Splatting: `spark`
  - Blender procedural scene/data generation: `infinigen`

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/openmoonray` (on macOS use `/private/tmp`) to verify the 8 pinned SHA-256 digests in `references/source.json`. Tool discovery is offline and sets `runtime_verified: false`.

2. **Plan for a heavy superbuild with submodules and Git LFS**:
   - The top-level repository is a super-repo; actual code lives across multiple git submodules and LFS assets. Clone with `git lfs install` and `git clone --recurse-submodules`.
   - The CMake superbuild (`building/CMakePresets.json`) downloads and compiles the full VFX Reference Platform dependency stack (OpenUSD, Embree, TBB, OpenSSL, etc.) into `$MOONRAY_WORK_ROOT` — reserve ample disk space, RAM, and build time before starting.

3. **Follow exact macOS (Apple silicon, macOS 14+) requirements (`building/macOS/README.md`)**:
   - Profiles: `macos-vfx2026`, `macos-vfx2025`, `macos-vfx2025-houdini21` (Metal XPU is automatically enabled on Apple silicon unified memory; no separate XPU preset exists).
   - **Full `Xcode.app` is mandatory** (Command Line Tools alone cannot compile Metal shaders): `sudo xcode-select --switch /Applications/Xcode.app/Contents/Developer`.
   - **macOS 26**: also install the Metal toolchain via `xcodebuild -downloadComponent MetalToolchain`.
   - Install only `cmake` (`>=3.24`) and `git-lfs` via Homebrew; let the superbuild build MoonRay's dependency libraries.
   - Cert caveat: OpenSSL symlinks `/etc/ssl/cert.pem`, so macOS Keychain-only custom CAs are ignored unless `SSL_CERT_FILE` is set.
   - Houdini caveat: source **only `scripts/macOS/setupHoudini.sh`** (not standalone `scripts/setup.sh`), and unset inherited `DYLD_LIBRARY_PATH` / `DYLD_FALLBACK_LIBRARY_PATH` if setup warns.

4. **Follow Rocky Linux 9 (`x86_64`) requirements (`building/Rocky9/README.md`)**:
   - Profiles: `rocky9-vfx2026` (GCC 14), `rocky9-vfx2026-xpu` (CUDA/OptiX), `rocky9-vfx2025` (GCC 11), `rocky9-vfx2025-xpu`, `rocky9-vfx2025-houdini21` (experimental).
   - Legacy system `tbb-devel` headers conflict with OpenUSD; remove or avoid them before configuring.
   - Review `building/scripts/install-rocky9-prerequisites.sh` before running with `sudo` because it enables EPEL/CRB and may replace `curl-minimal`.

5. **Configure, build, and smoke-test**:
   - Configure from checkout root: `cmake -S building --preset "$profile" -B "$MOONRAY_WORK_ROOT/build/$profile" -DMOONRAY_WORK_ROOT="$MOONRAY_WORK_ROOT"`.
   - Build (resumable on interruption): `cmake --build "$MOONRAY_WORK_ROOT/build/$profile" --target moonray`.
   - Verify: `bash building/scripts/smoke-test.sh "$MOONRAY_WORK_ROOT/install/${profile}-moonray-release" "renders/$profile" scalar vectorized auto xpu`.
   - Direct CLI rendering: `moonray -exec_mode auto -auto_affinity off -in scene.rdla -out out.png` or `HDMOONRAY_EXEC_MODE=auto USDIMAGINGGL_ENGINE_ENABLE_SCENE_INDEX=1 usdrecord -r Moonray ...`.

## Examples

- **Standalone Apple silicon CY2026 build**:
  ```bash
  git lfs install
  git clone --recurse-submodules https://github.com/OpenMoonRay/openmoonray.git
  cd openmoonray
  export MOONRAY_WORK_ROOT="$HOME/moonray-work"
  profile=macos-vfx2026
  cmake -S building --preset "$profile" -B "$MOONRAY_WORK_ROOT/build/$profile" -DMOONRAY_WORK_ROOT="$MOONRAY_WORK_ROOT"
  cmake --build "$MOONRAY_WORK_ROOT/build/$profile" --target moonray
  ```
- **Verify installation with supplied test scenes**:
  ```bash
  bash building/scripts/smoke-test.sh "$MOONRAY_WORK_ROOT/install/${profile}-moonray-release" "renders/$profile" scalar vectorized auto xpu
  ```

## Best practices

- Confirm with the user before starting the superbuild or running `sudo` prerequisite scripts because downloads and builds are very large.
- Keep `MOONRAY_WORK_ROOT` outside the `openmoonray/` git checkout so multiple profiles share `downloads/`.
- After dependency or SDK updates, clean the profile's `build/`, `build-moonray/`, `install/`, `context/`, and `src/` subdirs while preserving `downloads/`.
- Use root `CMakePresets.json` (`${profile}-release`/`-debug`) only after the superbuild has generated `context/<profile>/moonray-context.cmake`.

## References

- [references/upstream.md](references/upstream.md) — profile tables, macOS and Rocky Linux 9 caveats, `MOONRAY_WORK_ROOT` layout, and sibling routing.
- [references/source.json](references/source.json) — pinned `v2026.51.0` commit `4d9c3df7ef165d6251f52465ca39df384828fb82`, `Apache-2.0`, and 8 verified SHA-256 digests.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — 4 authored macOS build, Rocky 9, superbuild layout, and sibling-routing eval scenarios.
