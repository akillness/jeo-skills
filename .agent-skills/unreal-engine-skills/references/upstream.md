# Upstream Provenance: `EpicGames/unreal-engine-skills-for-claude-code-plugin`

- **Repository**: <https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin>
- **Pinned Commit**: `0e27bde2b55c5d3f6948532f4296aaa3654d8f4b` (`2026-10-23`)
- **License**: `MIT`
- **Primary Interface**: `mcp`

## Installation & Setup Channels

- Claude Code plugin marketplace: `/plugin install unreal-engine-skills-for-claude-code@claude-plugins-official`
- Unreal Editor console: `ModelContextProtocol.StartServer` and `ModelContextProtocol.GenerateClientConfig ClaudeCode`
- Optional offline-editor proxy: `Engine/Plugins/Experimental/ModelContextProtocol/Extras/Proxy` (`unreal_mcp_proxy`)

## Key Architecture & Concepts

- **30+ ToolsetRegistry Domains**: Blueprints, materials, Niagara, Control Rigs, Sequencer, State Trees, widgets, Gameplay Ability System, and automation testing.
- **Lazy Tool Search & SessionStart Hook**: `hooks/unreal-context.sh` detects Unreal projects (`UObject`/Slate/UHT conventions) and `bEnableToolSearch` exposes `list_toolsets`/`describe_toolset`/`call_tool`.
- **Boundaries**: Treat localhost MCP control as arbitrary code execution; route Unity/Godot MCP to `unity-mcp` or `godot-ai`; gate plugin installs and live editor actions with user confirmation.
