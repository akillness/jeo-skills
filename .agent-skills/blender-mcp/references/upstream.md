# MCP for Blender — Pinned Upstream Evidence

- **Repository**: <https://github.com/ahujasid/mcp-for-blender> (redirected from legacy `ahujasid/blender-mcp`)
- **PyPI package**: `mcp-for-blender` (legacy `uvx blender-mcp` remains an upstream compatibility alias)
- **Default branch**: `main`
- **Pinned commit**: `ed60f22a78d1a30e57178622092dcb6bda0fa9e6` (committed `2026-12-21`)
- **Package version (`pyproject.toml`)**: `2.7.0`
- **Addon version / protocol**: `2.11` / protocol `23` (`auto_start_server` defaults `True`; `allow_remote_connections` defaults `False`)
- **MCP surface (`server.py`)**: **19** `@mcp.tool` functions, **0** `@mcp.prompt` definitions
- **License (SPDX)**: **`GPL-3.0-or-later`** from `v2.4.0` onward (`LICENSE`); `v2.3.4` and earlier (up to commit `6105436`) remain available under `MIT` (`LICENSE-MIT`).
- **Releases/Tags**: no Git tags or GitHub Releases published — pin by commit SHA or PyPI version `2.7.0`.

## Critical Changes vs Legacy `1.9.4` Skill Pin

1. **Rename**: repository and canonical PyPI package renamed `blender-mcp` → `mcp-for-blender`.
2. **License change**: `MIT` → **`GPL-3.0-or-later`** starting at `v2.4.0`. For permissive non-GPL workflows, route to [`rust-blender-mcp`](../../rust-blender-mcp/SKILL.md) (`EL4CTEO/rust-blender-mcp`, `Apache-2.0`).
3. **Consolidated 19-tool MCP surface**: retired v1.9.4 tool names (including `export_scene`, per-provider search/download/poll tools, and `asset_creation_strategy` prompt) are gone. Use `search_assets`/`import_asset`, `generate_3d`, `rig_model`, `look`, `get_scene_info`, and `bpy.ops.export_scene.gltf`/`.fbx` via `execute_blender_code`.
4. **Auto-start localhost socket**: `addon.py` sets `auto_start_server = True` by default — once enabled, the unauthenticated arbitrary-Python localhost socket opens on every Blender launch. Turn Auto-Start off when idle and keep **Allow Remote Connections** disabled.
5. **Dec 2026 `TERMS_AND_CONDITIONS.md` telemetry & external/paid uploads**: content/screenshot/trajectory/manual-edit telemetry is now **opt-in** (disabled by default in addon preferences), **but a minimal anonymous usage record is still sent by default** unless `DISABLE_TELEMETRY=true` (or sibling env vars) is set. External/paid upload paths include **`render_cloud`** (RenderBoy), **`generate_image` / `generate_video`** (fal.ai or Premium; camera stills / layout video), **`generate_gaussian_world`** (World Labs Atlas), and **`generate_3d` / `rig_model`** (Meshy, Tripo, Hyper3D Rodin, Hunyuan3D — several via Premium with no separate provider key).
6. **Remote installers blocked**: do not run remote pipe-to-shell `install.sh` / `install.ps1` commands; prefer `uvx mcp-for-blender==2.7.0` or `pipx install mcp-for-blender==2.7.0`.
7. **Local Hunyuan3D-2 exclusion**: local `Tencent-Hunyuan/Hunyuan3D-2` community license explicitly excludes **South Korea, the EU, and the UK** (unlicensed there) and requires separate Tencent approval above 1M MAU.
8. **Blender 5.2 LTS API drift**: see [`../../blender-gamedev-skills/references/blender-52-lts-api-notes.md`](../../blender-gamedev-skills/references/blender-52-lts-api-notes.md).
