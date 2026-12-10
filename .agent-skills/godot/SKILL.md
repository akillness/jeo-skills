---
name: godot
description: >
  Operate godotengine/godot, the MIT cross-platform 2D and 3D game engine whose plain-text .tscn/.tres scenes and GDScript files are directly inspectable and editable by AI coding agents. Use when checking project scenes/scripts, running headless Godot CLI validation or export commands (godot --headless --path . --quit, --export-release), or planning SCons engine builds. Do not use for live Godot 4 editor MCP control (route to godot-ai), voxel terrain modules (route to godot-voxel-tools), or autonomous agent-built C# games (route to godogen). Triggers on: godot, godotengine, gdscript, tscn, godot headless, godot scons.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream runs Godot 4.x binaries or builds C++ source via SCons and Python 3.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/godotengine/godot
  upstream_commit: 300b860be5d5fed0432169c1e11aad66e3b73500
  pinned_at: "2026-12-10"
---
# Godot Engine (`godotengine/godot`)

Source-pinned operator guide for `godotengine/godot` (MIT), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate godotengine/godot, the MIT cross-platform 2D and 3D game engine whose plain-text .tscn/.tres scenes and GDScript files are directly inspectable and editable by AI coding agents. Use when checking project scenes/scripts, running headless Godot CLI validation or export commands (godot --headless --path . --quit, --export-release), or planning SCons engine builds. Do not use for live Godot 4 editor MCP control (route to godot-ai), voxel terrain modules (route to godot-voxel-tools), or autonomous agent-built C# games (route to godogen). Triggers on: godot, godotengine, gdscript, tscn, godot headless, godot scons.
- Boundary: Gate Godot binary/export-template downloads, C++ SCons builds, and release exports with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Inspect Godot binary (`godot` / `godot4`) and SCons availability before cloning or running project commands**
3. **Edit or audit plain-text `.tscn`, `.tres`, `project.godot`, and `.gd` scripts directly while preserving node UIDs and resource paths**
4. **Run headless validation before opening the editor or exporting: `godot --headless --path . --quit`**
5. **For source engine builds, follow `SConstruct` presets (`scons platform=macos|linuxbsd|windows`) only when custom C++ modules are needed**
6. **Gate binary downloads, export template installs, SCons compiles, and `--export-release` builds with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
