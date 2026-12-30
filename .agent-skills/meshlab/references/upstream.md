# Upstream Provenance: `cnr-isti-vclab/meshlab`

- **Repository**: <https://github.com/cnr-isti-vclab/meshlab>
- **Homepage**: <https://www.meshlab.net>
- **Branch**: `main` (tracks latest release + post-release bugfixes; `devel` tracks next release)
- **Pinned Commit**: `71e7b0b53cd98f520f84cb17b31bac6f1ef947cc` (`2026-07-24T08:20:29Z`)
- **Latest Release Tag**: `MeshLab-2025.07` (`ML_VERSION`: `2025.07`)
- **Pinned At**: `2026-12-30`
- **Verified License**: `GPL-3.0` (`LICENSE.txt`)

## Verified Plugin Highlights (`src/meshlabplugins/`)

- Cleaning & reconstruction: `filter_clean`, `filter_meshing`, `filter_trioptimize`, `filter_screened_poisson`, `filter_mesh_alpha_wrap`, `filter_mls`, `filter_plymc`, `filter_mesh_booleans`
- Alignment & parametrization: `edit_align`, `filter_icp`, `filter_isoparametrization`, `filter_parametrization`, `filter_texture`, `filter_texture_defragmentation`
- I/O: `io_base`, `io_gltf`, `io_3mf`, `io_collada`, `io_e57`, `io_3ds`, `io_ctm`, `io_x3d`, `io_pdb`, `io_txt`

## Source Build Requirements (`src/README.md`, `scripts/README.md`)

- 64-bit only; Qt `5.15`, CMake, `gcc`/`clang`/`msvc`, Ninja (required on Windows).
- Must clone with `--recursive` to fetch `src/vcglib` submodule.
- CMake downloads missing external dependencies (`src/external/`) during configuration.
- Known issue (`docs/known_issues.md`): Intel iris driver crash on right-click on Linux is a driver/Mesa issue.

## Security Audit Notes

- Read-only inspection via GitHub API at pinned commit `71e7b0b53cd98f520f84cb17b31bac6f1ef947cc`.
- Zero upstream source code, binaries, meshes, or textures vendored into `jeo-skills`; zero remote pipe-to-shell installers documented.

## Sibling Routing

- MIT runtime mesh/vertex-cache/LOD optimization -> `meshoptimizer`
- Browser GLB rigging/animation -> `mesh2motion`
- Blender modeling/retopology -> `blender-skills` / `3d-vibe-coding`
