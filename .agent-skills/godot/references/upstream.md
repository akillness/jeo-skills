# Upstream Provenance: `godotengine/godot`

- **Repository**: <https://github.com/godotengine/godot>
- **Pinned Commit**: `300b860be5d5fed0432169c1e11aad66e3b73500` (`2026-12-09`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Official binary downloads: <https://godotengine.org/download>
- Source repository: `git clone https://github.com/godotengine/godot.git`
- Headless project validation: `godot --headless --path /path/to/project --quit`
- SCons C++ build: `scons platform=linuxbsd|macos|windows`

## Key Architecture & Concepts

- **Plain-Text Scene & Resource Graph**: `.tscn`, `.tres`, `project.godot`, and `.gd` scripts are human- and agent-readable text files suited for diff-friendly edits.
- **Headless CLI Pipeline**: Supports non-GUI `--headless` script checks, scene verification, and `--export-release` automation.
- **Boundaries**: Route live Godot 4 MCP editing to `godot-ai`, voxel modules to `godot-voxel-tools`, and end-to-end autonomous builds to `godogen`; gate downloads, SCons builds, and exports with user confirmation.
