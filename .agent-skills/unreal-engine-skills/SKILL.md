---
name: unreal-engine-skills
description: >
  Operate EpicGames/unreal-engine-skills-for-claude-code-plugin, Epic's MIT-licensed Claude Code plugin (unreal-mcp, create-toolset, unreal-skill, and SessionStart hook) exposing 30+ Unreal Editor ToolsetRegistry domains (Blueprints, materials, Niagara, Control Rigs, Sequencer, State Trees, GAS, automation tests) via on-demand MCP tool search. Use when installing the plugin, starting ModelContextProtocol.StartServer, generating client configs, or bridging Unreal Editor via unreal_mcp_proxy. Do not use for Unity or Godot editor MCP (route to unity-mcp or godot-ai). Triggers on: unreal-engine-skills, unreal-mcp, EpicGames unreal plugin, ModelContextProtocol.StartServer, unreal_mcp_proxy.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream requires Unreal Editor with ModelContextProtocol + AllToolsets plugins and bash on PATH.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin
  upstream_commit: 0e27bde2b55c5d3f6948532f4296aaa3654d8f4b
  pinned_at: "2026-12-10"
---
# Unreal Engine Skills for Claude Code (`EpicGames/unreal-engine-skills-for-claude-code-plugin`)

Source-pinned operator guide for `EpicGames/unreal-engine-skills-for-claude-code-plugin` (MIT), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate EpicGames/unreal-engine-skills-for-claude-code-plugin, Epic's MIT-licensed Claude Code plugin (unreal-mcp, create-toolset, unreal-skill, and SessionStart hook) exposing 30+ Unreal Editor ToolsetRegistry domains (Blueprints, materials, Niagara, Control Rigs, Sequencer, State Trees, GAS, automation tests) via on-demand MCP tool search. Use when installing the plugin, starting ModelContextProtocol.StartServer, generating client configs, or bridging Unreal Editor via unreal_mcp_proxy. Do not use for Unity or Godot editor MCP (route to unity-mcp or godot-ai). Triggers on: unreal-engine-skills, unreal-mcp, EpicGames unreal plugin, ModelContextProtocol.StartServer, unreal_mcp_proxy.
- Boundary: Treat live Unreal MCP access as arbitrary local code execution; localhost port 8000 (/mcp) is not a trust boundary; gate plugin installs, .claude/settings.json writes, and live Unreal Editor tool calls with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Check bash availability (`PATH`, Git Bash/WSL on Windows) and verify Unreal Editor has `ModelContextProtocol` and `AllToolsets` plugins enabled**
3. **Install the official Claude Code plugin on demand: `/plugin install unreal-engine-skills-for-claude-code@claude-plugins-official` (add `anthropics/claude-plugins-official` if missing)**
4. **Start the in-editor server (`ModelContextProtocol.StartServer` on default port `8000` `/mcp`) and generate `.mcp.json` via `ModelContextProtocol.GenerateClientConfig ClaudeCode` (or configure `unreal_mcp_proxy`)**
5. **Discover and invoke toolsets lazily via `list_toolsets`, `describe_toolset`, and `call_tool` (keep `bEnableToolSearch` enabled to protect prompt cache)**
6. **Gate plugin installs, `.claude/settings.json` / `.mcp.json` writes, proxy launches, and live Unreal Editor mutations with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
