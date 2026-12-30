# Upstream Provenance: `google/filament`

- **Repository**: <https://github.com/google/filament>
- **Homepage / Docs**: <https://google.github.io/filament/>
- **Branch**: `main`
- **Pinned Commit**: `4ba9a34739acd325f3fad13cbd5fde3ca8b33eac` (`2026-12-29T19:24:21Z`)
- **Latest Release Tag**: `v1.82.0`
- **Pinned At**: `2026-12-30`
- **Verified License**: `Apache-2.0` (`LICENSE`)

## Key Host Tools (`tools/`)

- `matc` — material compiler (`.mat` -> `.filamat`); **must match runtime release**
- `cmgen` — IBL and cubemap generator
- `filamesh` — mesh converter
- `mipgen`, `resgen`, `uberz`, `matedit`, `matinfo`, `normal-blending`, `roughness-prefilter`, `specgen`, `diffimg`, `taa`

## Build Prerequisites (`BUILDING.md`, `CMakeLists.txt`)

- Core: CMake `>=3.22.1`, `clang >=17.0` (Linux/macOS; MSVC on Windows), `ninja >=1.10`.
- Unsupported: MSYS2 (`MSYSTEM`) on Windows triggers a fatal CMake error.
- macOS: `CMAKE_OSX_DEPLOYMENT_TARGET` is `11.0`; `OBJC`/`OBJCXX` languages are enabled for WebGPU on macOS.
- Android: Android Studio Quail+, Android SDK (`ANDROID_HOME`), Android NDK `>=29`, Java `21`. Maven group `com.google.android.filament` (e.g., `filament-android:1.82.0`).
- WebAssembly: Emscripten SDK (`EMSDK`), built with `./build.sh -p wasm release` -> `out/cmake-wasm-release/examples/`. JS bindings reside in `web/filament-js/`.

## Selected CMake Defaults

- `FILAMENT_ENABLE_RTTI`: `OFF`
- `FILAMENT_ENABLE_EXCEPTIONS`: `OFF` on iOS, `ON` elsewhere (required for Android JNI)
- `FILAMENT_USE_EXTERNAL_GLES3`: `OFF` (experimental)
- `FILAMENT_SKIP_SAMPLES`: `OFF`

## Security Audit Notes

- Read-only inspection via GitHub API at pinned commit `4ba9a34739acd325f3fad13cbd5fde3ca8b33eac`.
- Zero upstream source code, binaries, or images vendored into `jeo-skills`; zero remote pipe-to-shell installers documented.

## Sibling Routing

- Low-level cross-platform rendering framework -> `the-forge`
- Browser Three.js scenes -> `threejs-fundamentals`
- Offline production path tracing -> `openmoonray`
- Rust ECS game engine -> `bevy`
