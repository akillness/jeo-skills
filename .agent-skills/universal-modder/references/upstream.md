# Upstream Provenance: `rehan-remade/universal-modder`

- **Repository**: <https://github.com/rehan-remade/universal-modder>
- **Pinned Commit**: `a34eae75732d7fd5e7810abde188063e72829525` (`2026-11-19`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- um CLI: `uv tool install git+https://github.com/rehan-remade/universal-modder`
- Skills only: `npx skills add https://github.com/rehan-remade/universal-modder`
- Claude Code plugin: `/plugin marketplace add rehan-remade/universal-modder` then `/plugin install universal-modder@universal-modder`

## Key Architecture & Concepts

- **End-to-End Mod Pipeline**: Combines game recon, `knowledge/` field notes, `um fal` / `um comfy` / `um sprixen` / `um voidless` asset pipelines, in-game testing, and `ffmpeg` showcase clips.
- **Multi-Agent Packaging**: Ships unified `skills/`, `AGENTS.md`, `um` CLI, and MCP configs for Claude Code, Codex, Gemini CLI, Cursor, Copilot, and OpenCode.
- **Boundaries**: Strictly single-player/owned local modding (never anti-cheat bypass or multiplayer cheats); route standalone binary decompilation to `zword`; gate installs, game edits, and paid API spend with user confirmation.
