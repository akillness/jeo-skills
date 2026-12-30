---
name: polyhavenassets
description: >
  Operate Poly-Haven/polyhavenassets (v1.2.4, GPL-3.0), the official Poly Haven Blender Asset
  Browser add-on replacing the dead HTTP 404 Poly-Haven/polyhaven-blender repository URL.
  Integrates CC0 Poly Haven HDRIs, PBR textures, and 3D models into Blender 4.5 through 5.3
  (frozen at 5.3; Blender 5.4+ uses the new Poly Haven extension) with post-import resolution
  swapping up to 8K+, real-world scale, box mapping, adaptive displacement, node-tree proxy
  controls (pha_*), and bulk download/delete. Do not use for AI texture generation
  (dream-textures), Blender MCP control (blender-mcp, rust-blender-mcp), or procedural node
  authoring (material-maker). Triggers on: polyhavenassets, Poly-Haven/polyhavenassets, Poly
  Haven Blender addon, polyhaven-blender replacement, HDRI Asset Browser Blender, pha_hdri.
allowed-tools: Read Glob Grep Bash
compatibility: Blender 4.5.0 through 5.3 with Cycles enabled (Blender 5.4+ requires the Poly Haven extension). Preflight runs offline in Python 3.10+.
license: GPL-3.0
metadata:
  version: "1.0.0"
  source: https://github.com/Poly-Haven/polyhavenassets
  upstream_commit: 014da32f2e3a3ac81782451c802efbdc5a00de93
  release_tag: "v1.2.4"
  pinned_at: "2026-12-30"
---
# Poly Haven Assets (`Poly-Haven/polyhavenassets`)

Source-pinned operator guide for [`Poly-Haven/polyhavenassets`](https://github.com/Poly-Haven/polyhavenassets) release `v1.2.4` (commit `014da32f2e3a3ac81782451c802efbdc5a00de93`, `GPL-3.0`). **Official substitution note**: this repository replaces the dead HTTP `404` URL `Poly-Haven/polyhaven-blender` referenced in older curated lists. Zero upstream source files, icons, or downloaded assets are vendored in `jeo-skills`.

## When to use this skill

- Browse and import Poly Haven HDRIs, PBR textures, and 3D models directly inside Blender's native Asset Browser (`api.polyhaven.com`).
- Swap asset resolutions post-import (up to `8K+`), adjust real-world texture scale, enable adaptive displacement, switch UV/Box/World Box mapping, or bulk download/delete cached resolutions.
- Work with non-stored node-tree proxy properties (`pha_hdri_*`, `pha_tiling`, `pha_surface_mode`, `pha_model_*`).
- Verify the supported Blender version window (`4.5`–`5.3`) vs Blender `5.4+` extension migration.
- **Sibling Routing**:
  - Local Stable Diffusion texture generation in Blender: `dream-textures`
  - Agentic Blender scene control over MCP: `blender-mcp` / `rust-blender-mcp`
  - Procedural PBR material node authoring: `material-maker`

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/polyhavenassets` (on macOS use `/private/tmp`) to verify the 7 pinned SHA-256 digests in `references/source.json`. Tool discovery is offline and sets `runtime_verified: false`.

2. **Verify the official repository and Blender version window**:
   - **Dead URL substitution**: older guides cite `Poly-Haven/polyhaven-blender`, which returns HTTP `404`. Use **`Poly-Haven/polyhavenassets`**.
   - **Version window (`__init__.py`, `utils/blender_support.py`)**: requires Blender `>= 4.5.0` with the **Cycles** add-on enabled, and is **frozen at Blender `5.3`** (`LAST_SUPPORTED = (5, 3)`).
   - **Blender `5.4+`**: migrate to the new Poly Haven Blender extension (`https://phvn.io/extension-migration`).
   - **Blender `5.2` UI note**: Asset Libraries moved from `USERPREF_PT_file_paths_asset_libraries` to `USERPREF_PT_assets`.

3. **Respect licensing and distribution terms**:
   - Add-on source code is **`GPL-3.0`** (`LICENSE`).
   - Poly Haven assets fetched from `polyhaven.com` are free **`CC0`**.
   - Prebuilt packaged releases are sold via Superhive/Patreon to fund asset creation until Poly Haven reaches its stated 5,000-patron unlock goal.

4. **Use the add-on's non-destructive controls (`props.py`)**:
   - `World`: `pha_hdri_rotation`, `pha_hdri_strength`, `pha_hdri_warmth`, `pha_hdri_tint`, `pha_hdri_gamma`, `pha_hdri_saturation`, `pha_hdri_mirror`.
   - `Material` (texture): `pha_tiling`, `pha_rotation`, `pha_surface_mode`, `pha_displacement_scale`, `pha_normal_strength`, `pha_brightness`, `pha_saturation`, `pha_tint`, `pha_roughness`.
   - `Material` / `Collection` (model): `pha_model_brightness`, `pha_model_saturation`, `pha_model_tint`, `pha_model_roughness`.
   - These proxy properties store no datablock state and are not directly animatable — keyframe the underlying shader node socket instead.

5. **Keep network and updater settings safe**:
   - Leave `disable_ssl_verify` at its default `False`; never disable TLS certificate verification in normal operation.
   - Note `auto_check_update` defaults to `True` (`addon_updater_ops.py`) and checks remotely when Blender runs interactively. Confirm before invoking bulk downloads or bulk file deletions.

## Examples

- **Verify a local checkout against the pinned manifest**:
  ```bash
  python3 scripts/preflight.py --repo /private/tmp/polyhavenassets --json
  ```
- **Confirm supported Blender bounds from upstream code**:
  - `bl_info["blender"]`: `(4, 5, 0)`
  - `utils/blender_support.py`: `LAST_SUPPORTED = (5, 3)` (`MIGRATION_URL = "https://phvn.io/extension-migration"`)

## Best practices

- Always reference `Poly-Haven/polyhavenassets` rather than the obsolete 404 `Poly-Haven/polyhaven-blender` link.
- Keep `Cycles` enabled before enabling the add-on, because panel registration expects `CYCLES_PT_` parents.
- Use Bulk Delete Files inside add-on preferences when high-resolution `8K` HDRIs/textures consume excessive local disk space.
- Keyframe underlying shader sockets rather than `pha_*` proxy properties when animating HDRIs or textures.

## References

- [references/upstream.md](references/upstream.md) — HTTP 404 substitution note, Blender `4.5`–`5.3` matrix, `pha_*` proxy properties, and licensing/security notes.
- [references/source.json](references/source.json) — pinned `v1.2.4` commit `014da32f2e3a3ac81782451c802efbdc5a00de93`, `GPL-3.0`, and 7 verified SHA-256 digests.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — 4 authored substitution, version-window, proxy-property, and security eval scenarios.
