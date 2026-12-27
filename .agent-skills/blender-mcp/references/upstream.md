# MCP for Blender — Pinned Upstream Evidence

- **Repository**: <https://github.com/ahujasid/mcp-for-blender> (redirected from legacy `ahujasid/blender-mcp`)
- **PyPI package**: `mcp-for-blender` (legacy `uvx blender-mcp` remains an upstream compatibility alias)
- **Default branch**: `main`
- **Pinned commit**: `ed60f22a78d1a30e57178622092dcb6bda0fa9e6` (committed `2026-12-21`)
- **Package version (`pyproject.toml`)**: `2.7.0`
- **Addon version / protocol**: `2.11` / protocol `23`
- **License (SPDX)**: **`GPL-3.0-or-later`** from `v2.4.0` onward (`LICENSE`); `v2.3.4` and earlier (up to commit `6105436`) remain available under `MIT` (`LICENSE-MIT`).
- **Releases/Tags**: no Git tags or GitHub Releases published — pin by commit SHA or PyPI version.

## Critical Changes vs Legacy `1.9.4` Skill Pin

1. **Rename**: repository and canonical PyPI package renamed `blender-mcp` → `mcp-for-blender`.
2. **License change**: `MIT` → **`GPL-3.0-or-later`** starting at `v2.4.0`. For permissive non-GPL workflows, route to [`rust-blender-mcp`](../../rust-blender-mcp/SKILL.md) (`EL4CTEO/rust-blender-mcp`, `Apache-2.0`).
3. **Dec 2026 `TERMS_AND_CONDITIONS.md` telemetry & RenderBoy**: content/screenshot/trajectory/manual-edit telemetry is now **opt-in** (disabled by default in addon preferences), **but a minimal anonymous usage record is still sent by default** unless `DISABLE_TELEMETRY=true` (or `BLENDER_MCP_DISABLE_TELEMETRY` / `MCP_DISABLE_TELEMETRY`) is set. Cloud rendering via **RenderBoy** (`render_cloud`, `BLENDERMCP_RENDERBOY_TOKEN`) uploads a packed scene copy (stripping addon API keys); when telemetry consent is enabled, camera view, first rendered frame, job ID, frames, cost, and outcome are also collected.
4. **Remote installers blocked**: README documents remote pipe-to-shell `install.sh` / `install.ps1` commands — do not execute them blindly; prefer `uvx mcp-for-blender==2.7.0` or `pipx install mcp-for-blender==2.7.0`.
5. **Local Hunyuan3D-2 exclusion**: local `Tencent-Hunyuan/Hunyuan3D-2` community license explicitly excludes **South Korea, the EU, and the UK** (unlicensed there) and requires separate Tencent approval above 1M MAU.
6. **Blender 5.2 LTS API drift**: see [`../../blender-gamedev-skills/references/blender-52-lts-api-notes.md`](../../blender-gamedev-skills/references/blender-52-lts-api-notes.md) for Slotted Actions (`action_slot`), `BLENDER_EEVEE`, socket renames, `scene.compositing_node_group`, and `--factory-startup --python-exit-code 1`.

## Security Baseline

- Keep the unauthenticated TCP socket strictly on `127.0.0.1` / `localhost` (SSH tunnel for remote hosts).
- Recommend `BLENDER_MCP_SAFE_MODE=1` on every session touching third-party assets (model-path guard only, not a sandbox).
- Report credential env-var presence as set/unset only; never print values.
