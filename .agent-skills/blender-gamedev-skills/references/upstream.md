# Upstream Provenance: `arjun988/blender-skills`

- **Repository**: <https://github.com/arjun988/blender-skills>
- **Pinned Commit**: `904f095d8f36a6e72adaebb08d07f884a074743d` (`2026-11-06`)
- **License**: `MIT`
- **Primary Interface**: `hybrid`

## Installation & Setup Channels

- Clone source: `git clone https://github.com/arjun988/blender-skills.git`
- Claude Code / Cursor copy: copy selected skills from `.claude/skills/` into target project `.claude/skills/` or `.cursor/skills/`
- MCP setup reference: `docs/BLENDER_MCP_SETUP.md` and `QUICKSTART.md`

## Key Architecture & Concepts

- **94 Game-Art Specialist Skills**: Covers production stages from graybox blockout through retopology, UV/baking, rigging, and Unity/Unreal/Godot export.
- **Collision-Aware Distinction**: Separate from `blender-skills` (`EL4CTEO/blender-skills` 28 workflows) and from MCP transport servers (`blender-mcp`, `rust-blender-mcp`).
- **Boundaries**: Prefer project-scoped selective copies; gate clones, folder copies, and live Blender MCP runs with user confirmation.
