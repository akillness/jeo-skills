---
name: godot-ai
description: >
  Operate hi-godot/godot-ai, an MIT MCP server and Godot 4.7+ AssetLib addon (addons/godot_ai/) exposing 46 tools and 120+ operations for scene construction, node/script editing, parse-validated GDScript, signals, UI, materials, animation, particles, and cameras across 26 MCP clients via godot-ai attach. Use when installing or updating the Godot AI addon, configuring project vs global MCP client scope, or driving a live Godot 4 editor over MCP. Do not use for plain headless Godot CLI checks or SCons builds (route to godot). Triggers on: godot-ai, hi-godot, godot_ai, godot 4 mcp, godot-ai attach.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream requires Godot 4.7+ and uv (Python server runner).
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/hi-godot/godot-ai
  upstream_commit: 24e776c39681bd0643a8182e8281b8b1bbd0abd1
  pinned_at: "2026-12-10"
---
# Godot AI (`hi-godot/godot-ai`)

Source-pinned operator guide for `hi-godot/godot-ai` (MIT), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate hi-godot/godot-ai, an MIT MCP server and Godot 4.7+ AssetLib addon (addons/godot_ai/) exposing 46 tools and 120+ operations for scene construction, node/script editing, parse-validated GDScript, signals, UI, materials, animation, particles, and cameras across 26 MCP clients via godot-ai attach. Use when installing or updating the Godot AI addon, configuring project vs global MCP client scope, or driving a live Godot 4 editor over MCP. Do not use for plain headless Godot CLI checks or SCons builds (route to godot). Triggers on: godot-ai, hi-godot, godot_ai, godot 4 mcp, godot-ai attach.
- Boundary: Never extract a new archive over an existing addons/godot_ai/ directory (use in-editor Update); note C# scripts are text-only; gate uv installs, AssetLib/addon updates, and MCP config writes with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Verify `uv`, `python3`, and Godot 4.7+ availability before installing the addon**
3. **Install `addons/godot_ai/` from Godot AssetLib or a GitHub release, enable Project -> Project Settings -> Plugins -> Godot AI, and use the dock's `Update` button (never overwrite manually)**
4. **Configure clients from the Godot AI dock (`Configure` / `Configure all`) using `godot-ai attach` stdio transport, setting `godot_ai/mcp_client_scope` to `project` or `user` explicitly**
5. **Use GDScript for parse-validated hot reloads; treat C# edits (`script_create`/`script_patch`) as text-only without .NET compiler diagnostics**
6. **Gate `uv` installs, plugin updates, `.mcp.json` / global client config edits, and live scene mutations with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Legacy / pluginless Godot MCP comparison (`Coding-Solo/godot-mcp`): [references/godot-mcp-alternatives.md](references/godot-mcp-alternatives.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
