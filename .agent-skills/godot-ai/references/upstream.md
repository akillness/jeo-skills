# Upstream Provenance: `hi-godot/godot-ai`

- **Repository**: <https://github.com/hi-godot/godot-ai>
- **Pinned Commit**: `24e776c39681bd0643a8182e8281b8b1bbd0abd1` (`2026-12-07`)
- **License**: `MIT`
- **Primary Interface**: `mcp`

## Installation & Setup Channels

- uv runtime: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Godot plugin: AssetLib (`Godot AI`) or release extract into `addons/godot_ai/`
- Client attach transport: `godot-ai attach` configured from the Godot AI dock (`Configure`)

## Key Architecture & Concepts

- **46 Tools & 120+ Editor Operations**: Builds scenes, nodes, parse-validated GDScript, signals, UI, materials, animation, particles, and environments inside a live Godot 4.7+ editor.
- **Authenticated Stdio Attach & Scope Control**: Uses rotating local credentials via `godot-ai attach` (bare `http://127.0.0.1:8000/mcp` cannot auth) and supports `user` vs `project` `mcp_client_scope`.
- **Boundaries**: Route plain headless Godot CLI / SCons work to `godot`; never extract updates over existing `addons/godot_ai/`; gate installs and MCP config writes with user confirmation.
