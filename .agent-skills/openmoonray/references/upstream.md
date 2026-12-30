# Upstream Provenance: `OpenMoonRay/openmoonray`

- **Repository**: <https://github.com/OpenMoonRay/openmoonray>
- **Homepage / Docs**: <https://openmoonray.org/> / <https://docs.openmoonray.org/>
- **Branch**: `main`
- **Pinned Commit**: `4d9c3df7ef165d6251f52465ca39df384828fb82` (`2026-12-23T18:04:48Z`)
- **Latest Release Tag**: `v2026.51.0`
- **Pinned At**: `2026-12-30`
- **Verified License**: `Apache-2.0` (`LICENSE`; third-party notices in `THIRD-PARTY.md`)

## Build Profiles (`building/CMakePresets.json`, `CMakePresets.json`)

- **macOS (Apple silicon, macOS 14+)**: `macos-vfx2026`, `macos-vfx2025`, `macos-vfx2025-houdini21` (Metal XPU built in automatically; full `Xcode.app` required; `xcodebuild -downloadComponent MetalToolchain` on macOS 26; CMake `>=3.24` and `git-lfs` only via Homebrew).
- **Rocky Linux 9 (`x86_64`)**: `rocky9-vfx2026` (GCC 14), `rocky9-vfx2026-xpu` (CUDA/OptiX), `rocky9-vfx2025` (GCC 11), `rocky9-vfx2025-xpu`, `rocky9-vfx2025-houdini21` (experimental). System `tbb-devel` conflicts with OpenUSD.

## Superbuild vs Root Presets

- `building/CMakePresets.json`: full superbuild downloading/compiling VFX Reference Platform deps into `$MOONRAY_WORK_ROOT` (`build/`, `build-moonray/`, `install/`, `context/`, `src/`, `logs/`, `downloads/`).
- Root `CMakePresets.json`: optional MoonRay-only developer builds (`-release`/`-debug`) reusing installed deps via `MOONRAY_DEPENDENCY_CONTEXT`.
- Large disk/RAM/build-time footprint: plan ample storage before building.

## macOS Runtime Caveats

- Certificates added only to macOS Keychain are not visible to OpenSSL (uses `/etc/ssl/cert.pem` symlink); set `SSL_CERT_FILE` if custom CA trust is needed.
- For Houdini 21, source only `scripts/macOS/setupHoudini.sh` (not `scripts/setup.sh`) and unset inherited `DYLD_LIBRARY_PATH` / `DYLD_FALLBACK_LIBRARY_PATH` if warned.

## Security Audit Notes

- Read-only inspection via GitHub API at pinned commit `4d9c3df7ef165d6251f52465ca39df384828fb82`.
- Zero upstream source code, binaries, submodules, or LFS assets vendored into `jeo-skills`; zero remote pipe-to-shell installers documented.

## Sibling Routing

- Real-time cross-platform PBR engine -> `filament`
- Browser Gaussian Splatting -> `spark`
- Blender procedural worlds -> `infinigen`
