# Upstream Provenance: `Poly-Haven/polyhavenassets`

- **Repository**: <https://github.com/Poly-Haven/polyhavenassets>
- **Docs**: <https://docs.polyhaven.com/en/guides/blender-addon>
- **Branch**: `main`
- **Pinned Commit**: `014da32f2e3a3ac81782451c802efbdc5a00de93` (`2026-12-01T14:17:42Z`)
- **Latest Release Tag**: `v1.2.4`
- **Pinned At**: `2026-12-30`
- **Verified License**: `GPL-3.0` (`LICENSE`; Poly Haven assets fetched via `api.polyhaven.com` are `CC0`)

## Substitution Notice

- `Poly-Haven/polyhavenassets` is the official Poly Haven Blender Asset Browser repository replacing the dead HTTP `404` URL `Poly-Haven/polyhaven-blender` cited in older lists.

## Blender Version Compatibility (`__init__.py`, `utils/blender_support.py`)

- Minimum version: Blender `4.5.0` (requires Cycles add-on enabled).
- Maximum version: frozen at Blender `5.3` (`LAST_SUPPORTED = (5, 3)`).
- Blender `5.4+`: use the new Poly Haven extension (<https://phvn.io/extension-migration>).
- Blender `5.2+`: Asset Libraries panel moved to `USERPREF_PT_assets`.

## Key Features & Proxy Properties (`README.md`, `props.py`)

- Asset Browser integration for HDRIs, PBR textures, and 3D models (`DATA_DIR` under Blender `data/polyhaven`).
- Resolution swap (up to 8K+), real-world texture scale, one-click adaptive displacement, UV/Box/World Box mapping, Bulk Download, Bulk Delete Files.
- Non-stored, non-animatable node-tree proxy properties: `pha_hdri_*`, `pha_tiling`, `pha_rotation`, `pha_surface_mode`, `pha_displacement_scale`, `pha_normal_strength`, `pha_brightness`, `pha_saturation`, `pha_tint`, `pha_roughness`, `pha_model_*`.

## Security & Privacy Notes

- `disable_ssl_verify` defaults to `False` — keep TLS verification enabled.
- `auto_check_update` defaults to `True`; remote checks hit Poly Haven/GitHub endpoints when Blender runs interactively.
- Read-only inspection via GitHub API at pinned commit `014da32f2e3a3ac81782451c802efbdc5a00de93`; zero upstream code, icons, or assets vendored.

## Sibling Routing

- AI texture generation inside Blender -> `dream-textures`
- Blender MCP automation -> `blender-mcp` / `rust-blender-mcp`
- Procedural node materials -> `material-maker`
