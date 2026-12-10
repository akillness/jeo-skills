---
name: ohmygame
description: >
  Operate WhiteTowerAI/ohmygame, an Apache-2.0 open-source AI game studio app (macOS/Windows Electron or Bun/Node web renderer) uniting design docs, 2D/3D/video/audio canvas, live preview, self-playtesting, engine plugins (Godot, Unity, Unreal, Blender, Aseprite, Tiled), and multiplayer web publishing with BYOK across 40+ providers or Claude Code/Codex/OpenCode over MCP. Use when building OhMyGame from source (bun install --frozen-lockfile && bun run dev|dev:desktop), connecting external MCP agents, or configuring studio plugins. Do not use for DeepSeek Harness sidebar one-sentence games (route to dsh-game-studio) or autonomous Godot/Bevy/Babylon repo generation (route to godogen). Triggers on: ohmygame, WhiteTowerAI ohmygame, one-person game studio app, bun run dev:desktop ohmygame.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream builds from source with Bun 1.4.5+ and Node.js 22.19+ or ships macOS/Windows desktop binaries.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/WhiteTowerAI/ohmygame
  upstream_commit: 12f7e671c7db48ec2e55f2d1d1e81435d21e82ed
  pinned_at: "2026-12-10"
---
# OhMyGame (`WhiteTowerAI/ohmygame`)

Source-pinned operator guide for `WhiteTowerAI/ohmygame` (Apache-2.0), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate WhiteTowerAI/ohmygame, an Apache-2.0 open-source AI game studio app (macOS/Windows Electron or Bun/Node web renderer) uniting design docs, 2D/3D/video/audio canvas, live preview, self-playtesting, engine plugins (Godot, Unity, Unreal, Blender, Aseprite, Tiled), and multiplayer web publishing with BYOK across 40+ providers or Claude Code/Codex/OpenCode over MCP. Use when building OhMyGame from source (bun install --frozen-lockfile && bun run dev|dev:desktop), connecting external MCP agents, or configuring studio plugins. Do not use for DeepSeek Harness sidebar one-sentence games (route to dsh-game-studio) or autonomous Godot/Bevy/Babylon repo generation (route to godogen). Triggers on: ohmygame, WhiteTowerAI ohmygame, one-person game studio app, bun run dev:desktop ohmygame.
- Boundary: Gate desktop binary downloads, `bun install --frozen-lockfile`, BYOK provider API spend, telemetry settings on release builds, and public Community/multiplayer publishes with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Verify Bun (`1.4.5+`) and Node.js (`22.19+`) availability before building from source**
3. **Clone `WhiteTowerAI/ohmygame` and bootstrap on demand (`bun install --frozen-lockfile`, then `bun run dev` or `bun run dev:desktop`; source builds emit zero telemetry)**
4. **Connect your own model keys (40+ providers) or wire Claude Code / Codex / OpenCode via `docs/external-agents.md` MCP endpoints without sharing API keys in files or logs**
5. **Enable only needed engine/platform plugins (`Godot`, `Unity`, `Unreal`, `Blender`, `Aseprite`, `Tiled`, WeChat/Douyin) and verify games with live self-playtesting before publishing**
6. **Gate binary downloads, dependency installs, BYOK paid generation, and public `ohmygame.ai` publishing with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
