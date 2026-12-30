---
name: filament
description: >
  Operate google/filament (v1.82.0, Apache-2.0), a compact cross-platform real-time physically
  based rendering engine for Android, iOS, Linux, macOS, Windows, WebGPU, and WebGL2/WASM.
  Use when integrating Filament runtime libraries (such as Maven filament-android), matching
  host-side asset tools (matc, cmgen, filamesh, mipgen, resgen, uberz) to the runtime version,
  or building native and Emscripten WASM targets with build.sh, CMake >=3.22.1, clang >=17.0,
  and ninja >=1.10. Do not use for low-level DX12/Vulkan/Metal engine framework work (the-forge),
  browser Three.js scenes (threejs-fundamentals), offline production path tracing (openmoonray),
  or Rust ECS games (bevy). Triggers on: google/filament, Filament PBR, matc, cmgen, filamesh,
  filament-android, filament.wasm, filament-js.
allowed-tools: Read Glob Grep Bash
compatibility: CMake >=3.22.1, clang >=17.0 (Linux/macOS; MSVC on Windows; MSYS2 unsupported), ninja >=1.10; Android NDK >=29 & Java 21 for Android; EMSDK for WASM. Preflight runs offline in Python 3.10+.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/google/filament
  upstream_commit: 4ba9a34739acd325f3fad13cbd5fde3ca8b33eac
  release_tag: "v1.82.0"
  pinned_at: "2026-12-30"
---
# Filament (`google/filament`)

Source-pinned operator guide for [`google/filament`](https://github.com/google/filament) release `v1.82.0` (commit `4ba9a34739acd325f3fad13cbd5fde3ca8b33eac`, `Apache-2.0`). Covers runtime integration, strict tool-to-runtime version matching (`matc`, `cmgen`), native CMake/clang builds, Android and WebAssembly/Emscripten targets, and platform constraints. Zero upstream source files, binaries, or images are vendored in `jeo-skills`.

## When to use this skill

- Integrate Filament's real-time PBR engine on Android (`com.google.android.filament:filament-android:1.82.0`), iOS, desktop, WebGPU, or WebGL2/WASM (`web/filament-js/`).
- Compile `.mat` materials to `.filamat` with `matc`, generate IBL/cubemap assets with `cmgen`, or run `filamesh`, `mipgen`, `resgen`, and `uberz`.
- Build Filament from source using `./build.sh` for native desktop or Emscripten WebAssembly targets.
- **Sibling Routing**:
  - Low-level Vulkan/DX12/Metal rendering framework: `the-forge`
  - Browser-first Three.js scene development: `threejs-fundamentals`
  - Offline production film path tracing: `openmoonray`
  - Rust ECS game engine: `bevy`

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/filament` (on macOS use `/private/tmp`) to verify the 7 pinned SHA-256 digests in `references/source.json`. Tool discovery is offline and sets `runtime_verified: false`.

2. **Enforce strict tool-to-runtime version matching**:
   - Always obtain host-side tools (`matc`, `cmgen`, `filamesh`, `mipgen`, `resgen`, `uberz`) from the **exact same release** as the runtime library (for example, `v1.82.0`).
   - Material bytecode compiled by a mismatched `matc` fails to load or misbehaves at runtime.

3. **Verify platform toolchain prerequisites (`BUILDING.md`, `CMakeLists.txt`)**:
   - Core: CMake `>=3.22.1`, `clang >=17.0` (Linux/macOS; MSVC on Windows), `ninja >=1.10`.
   - Windows caveat: **MSYS2 (`MSYSTEM`) is explicitly unsupported** and aborts CMake configuration.
   - macOS: `CMAKE_OSX_DEPLOYMENT_TARGET` is `11.0`; Objective-C/Objective-C++ are enabled for WebGPU on macOS.
   - Android: Android Studio Quail+, Android SDK (`ANDROID_HOME`), Android NDK `>=29`, Java `21`.
   - WebAssembly: activate Emscripten SDK (`EMSDK`) and source `emsdk_env.sh` before building.

4. **Build native or WebAssembly targets**:
   - Native desktop (`out/debug/`, `out/release/`): `./build.sh debug`, `./build.sh release`, add `-i` to install artifacts, or `-c` for a clean rebuild if `out/` breaks.
   - WebAssembly/WebGL: `./build.sh -p wasm release` produces `filament.wasm`, `filament.js`, and compiled sample assets in `out/cmake-wasm-release/examples/`. Serve over HTTP (not `file://`) due to CORS and WASM MIME requirements.

5. **Confirm before downloading large SDKs or running clean/full builds**:
   - Building Filament from source with samples/third-party deps requires substantial CPU time and disk space; prefer official release archives when only prebuilt runtime libraries and `matc`/`cmgen` are needed.

## Examples

- **Android Gradle dependency (pinned to `1.82.0`)**:
  ```gradle
  dependencies {
      implementation 'com.google.android.filament:filament-android:1.82.0'
  }
  ```
- **Build Filament WebAssembly target and examples**:
  ```bash
  source /path/to/emsdk/emsdk_env.sh
  ./build.sh -p wasm release
  ```

## Best practices

- Never mix `matc` or `cmgen` from one Filament tag with a runtime library from another tag.
- Keep `FILAMENT_ENABLE_RTTI` at its default `OFF` unless a host integration strictly requires C++ RTTI; note `FILAMENT_ENABLE_EXCEPTIONS` defaults to `OFF` on iOS and `ON` elsewhere (required for Android JNI).
- Use `web/README.md` guidance to serve `filament.wasm` over a local HTTP server instead of opening HTML directly.
- Consult upstream `skills/` only when contributing directly to `google/filament` itself.

## References

- [references/upstream.md](references/upstream.md) — toolchain matrix, host tools, build flags, and sibling routing.
- [references/source.json](references/source.json) — pinned `v1.82.0` commit `4ba9a34739acd325f3fad13cbd5fde3ca8b33eac`, `Apache-2.0`, and 7 verified SHA-256 digests.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — 4 authored version-lock, build, WASM, and sibling-routing eval scenarios.
