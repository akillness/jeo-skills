---
name: unity-mcp
description: >
  Operate CoplayDev/unity-mcp, the MIT-licensed MCP bridge connecting AI assistants to a live Unity Editor (2021.3 LTS to 6.x) with 50 tool entrypoints for scenes, GameObjects, C# scripts, Roslyn validation, assets, tests, profiling, and multi-instance routing. Use when installing the Unity Package Manager MCP package, configuring MCP clients from Window -> MCP for Unity, or automating live Unity Editor workflows. Do not use for headless Unity CLI builds or UPM manifest management without the Editor MCP bridge (route to unity-cli or unity-skills). Triggers on: unity-mcp, CoplayDev unity-mcp, MCPForUnity, unity editor mcp, unity roslyn mcp.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream requires Unity 2021.3 LTS to 6.x and Python 3.10+ via uv.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/CoplayDev/unity-mcp
  upstream_commit: 19b66ecef4ac3a9be22a7a62ea21accb975c39e7
  pinned_at: "2026-12-10"
---
# MCP for Unity (`CoplayDev/unity-mcp`)

Source-pinned operator guide for `CoplayDev/unity-mcp` (MIT), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate CoplayDev/unity-mcp, the MIT-licensed MCP bridge connecting AI assistants to a live Unity Editor (2021.3 LTS to 6.x) with 50 tool entrypoints for scenes, GameObjects, C# scripts, Roslyn validation, assets, tests, profiling, and multi-instance routing. Use when installing the Unity Package Manager MCP package, configuring MCP clients from Window -> MCP for Unity, or automating live Unity Editor workflows. Do not use for headless Unity CLI builds or UPM manifest management without the Editor MCP bridge (route to unity-cli or unity-skills). Triggers on: unity-mcp, CoplayDev unity-mcp, MCPForUnity, unity editor mcp, unity roslyn mcp.
- Boundary: Gate UPM package installs, client MCP config overwrites, remote server auth exposure, and live Unity C#/scene mutations with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Check Python 3.10+ (`uv`) and Unity (2021.3 LTS-6.x) availability before modifying project packages**
3. **Install `MCPForUnity` via Unity Package Manager Git URL (`https://github.com/CoplayDev/unity-mcp.git?path=/MCPForUnity#main`) or OpenUPM (`openupm add com.coplaydev.unity-mcp`)**
4. **Open `Window -> MCP for Unity -> Configure All Detected Clients` and select only the tool groups needed (`vfx`, `animation`, `ui`, `testing`)**
5. **Enable Roslyn script validation and verify multi-instance routing when multiple Unity Editors are open**
6. **Gate UPM installs, MCP client config writes, remote server auth setup, and destructive scene/script edits with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
