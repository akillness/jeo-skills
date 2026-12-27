---
name: blender-gamedev-skills
description: >
  Operate arjun988/blender-skills (v1.3.0, MIT), a pack of 94 specialist Blender game-art skills covering blockout, modeling, topology, UV unwrapping, texture baking, rigging, and game-engine export pipelines for Cursor, Claude Code, Kiro, and Codex via Blender MCP. Use when adopting or inspecting arjun988/blender-skills (.claude/skills/, .cursor/skills/, QUICKSTART.md) for end-to-end Blender game asset pipelines. Do not use for the 28-workflow EL4CTEO/blender-skills suite (route to blender-skills) or live Blender MCP server setup (route to blender-mcp or rust-blender-mcp). Triggers on: arjun988/blender-skills, 94 blender skills, blender-gamedev-skills, blender game art pipeline.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream targets Cursor, Claude Code, Kiro, and Codex alongside a live Blender MCP connection.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/arjun988/blender-skills
  upstream_commit: 904f095d8f36a6e72adaebb08d07f884a074743d
  pinned_at: "2026-12-10"
---
# Blender GameDev Skills (`arjun988/blender-skills`)

Source-pinned operator guide for `arjun988/blender-skills` (MIT), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate arjun988/blender-skills (v1.3.0, MIT), a pack of 94 specialist Blender game-art skills covering blockout, modeling, topology, UV unwrapping, texture baking, rigging, and game-engine export pipelines for Cursor, Claude Code, Kiro, and Codex via Blender MCP. Use when adopting or inspecting arjun988/blender-skills (.claude/skills/, .cursor/skills/, QUICKSTART.md) for end-to-end Blender game asset pipelines. Do not use for the 28-workflow EL4CTEO/blender-skills suite (route to blender-skills) or live Blender MCP server setup (route to blender-mcp or rust-blender-mcp). Triggers on: arjun988/blender-skills, 94 blender skills, blender-gamedev-skills, blender game art pipeline.
- Boundary: Keep distinct from existing `blender-skills` (EL4CTEO/blender-skills); gate repository clones, global `.claude/skills/` or `.cursor/skills/` copies, and live Blender MCP execution with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Confirm whether the user wants `arjun988/blender-skills` (this 94-skill game-art pack) rather than `EL4CTEO/blender-skills` (`blender-skills`) or the MCP server itself (`blender-mcp` / `rust-blender-mcp`)**
3. **Inspect `QUICKSTART.md`, `version.json`, and `SKILLS_GUIDE.md` in `arjun988/blender-skills` before copying skill folders**
4. **Selectively install into `.claude/skills/` or `.cursor/skills/` per project instead of overwriting unrelated local skills**
5. **Pair with `blender-mcp` or `rust-blender-mcp` when executing blockout -> rig -> export steps inside a live Blender instance**
6. **Gate clones, skill-directory copies, and live Blender MCP commands with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Blender 5.2 LTS Python API migration notes: [references/blender-52-lts-api-notes.md](references/blender-52-lts-api-notes.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
