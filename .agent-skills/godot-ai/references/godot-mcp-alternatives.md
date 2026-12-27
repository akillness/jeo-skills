# Godot MCP Alternatives & Legacy Bridge Comparison

Comparison between `godot-ai` (primary live Godot 4.7+ MCP bridge), plain `godot` CLI workflows, and `Coding-Solo/godot-mcp` (legacy pluginless CLI wrapper).

## Option Matrix

| Option | Upstream / Pin | License | Godot Target | Surface | Status |
|--------|----------------|---------|--------------|---------|--------|
| **`godot-ai`** (primary) | `hi-godot/godot-ai` @ `24e776c39681bd0643a8182e8281b8b1bbd0abd1` | `MIT` | Godot `4.7+` | Live AssetLib addon (`addons/godot_ai/`), 46 tools / 120+ ops, authenticated `godot-ai attach` | Active |
| **`godot`** (CLI / text) | `godotengine/godot` | `MIT` | Any Godot 4.x | Direct plain-text `.tscn`/`.tres`/GDScript editing + headless CLI checks/builds | Active |
| **`Coding-Solo/godot-mcp`** (legacy alternative) | `Coding-Solo/godot-mcp` @ `1209744fad78f3998f98c7394fd0f6ef50da5281` (`package.json` `0.1.1`) | `MIT` | Godot `4.0–4.6` (no editor plugin required) | Node.js stdio MCP wrapper exposing 14 tools + bundled `src/scripts/godot_operations.gd` | **Stale (8+ months)** |

## Static Audit of `Coding-Solo/godot-mcp`

Inspected at commit `1209744fad78f3998f98c7394fd0f6ef50da5281` (`2026-04-16`):

- **Maintenance freshness**: last push `2026-04-16T23:37:00Z` (**8+ months stale**), `76` open issues, **0 Git tags / 0 GitHub Releases**.
- **Dependencies**: pins legacy `@modelcontextprotocol/sdk` `0.6.0` (outdated compared to current MCP SDK releases) alongside `axios` `^1.7.9` and `fs-extra` `^11.2.0`.
- **Tool surface (14 tools)**: `launch_editor`, `run_project`, `get_debug_output`, `stop_project`, `get_godot_version`, `list_projects`, `get_project_info`, `create_scene`, `add_node`, `load_sprite`, `export_mesh_library`, `save_scene`, `get_uid`, `update_project_uids`.
- **Process/path security check (`src/index.ts`, 71,254 bytes)**: uses `execFile` (13 sites), `spawn` (2 sites), and `validatePath` (23 sites) with **0** `exec(`, `execAsync`, or `shell: true` calls — reducing shell-injection exposure, though headless GDScript execution still runs project code inside Godot.

## Decision Rule

- Use **`godot-ai`** for Godot `4.7+` projects needing rich live scene/node/material/animation editing.
- Use **`godot`** when editing `.tscn`/`.tres`/`.gd` directly or running CI headless tests/exports.
- Consider `Coding-Solo/godot-mcp` only as a temporary pluginless launch/debug fallback on legacy Godot `4.0–4.6` repos after explicit user review of its stale status and pinned `@modelcontextprotocol/sdk@0.6.0` dependency.
