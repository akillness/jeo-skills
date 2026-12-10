---
name: dsh-game-studio
description: >
  Operate ZSeven-W/dsh-game-studio (@zseven-w/dsh-game-studio, MIT), a 16-tool MCP game studio plugin for DeepSeek Harness, Codex Desktop, Claude Desktop/Code, and Antigravity featuring 2D top-down and 3D Three.js voxel templates, cost-approved AI art (game_studio_generate_asset), headless Chrome/Edge autoplay testing (game_studio_playtest), version rollback (game_studio_restore_version), single-file HTML and <4 MB WeChat Mini Game export, Cloudflare Quick Tunnel sharing, and GitHub Pages publishing. Use when installing or running DSH Game Studio tools. Do not use for full Electron multi-engine studio apps (route to ohmygame) or AGX learning-game harnesses (route to game-anything). Triggers on: dsh-game-studio, @zseven-w/dsh-game-studio, game_studio_playtest, game_studio_export_wechat, DeepSeek Harness game studio.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream runs Node.js (@zseven-w/dsh-game-studio) with headless Chrome/Edge for playtests and optional gh/cloudflared.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/ZSeven-W/dsh-game-studio
  upstream_commit: 0b830dd81cfede23b9299e732d1f7e525ab8f94e
  pinned_at: "2026-12-10"
---
# DSH Game Studio (`ZSeven-W/dsh-game-studio`)

Source-pinned operator guide for `ZSeven-W/dsh-game-studio` (MIT), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate ZSeven-W/dsh-game-studio (@zseven-w/dsh-game-studio, MIT), a 16-tool MCP game studio plugin for DeepSeek Harness, Codex Desktop, Claude Desktop/Code, and Antigravity featuring 2D top-down and 3D Three.js voxel templates, cost-approved AI art (game_studio_generate_asset), headless Chrome/Edge autoplay testing (game_studio_playtest), version rollback (game_studio_restore_version), single-file HTML and <4 MB WeChat Mini Game export, Cloudflare Quick Tunnel sharing, and GitHub Pages publishing. Use when installing or running DSH Game Studio tools. Do not use for full Electron multi-engine studio apps (route to ohmygame) or AGX learning-game harnesses (route to game-anything). Triggers on: dsh-game-studio, @zseven-w/dsh-game-studio, game_studio_playtest, game_studio_export_wechat, DeepSeek Harness game studio.
- Boundary: Require approval before `game_studio_generate_asset` OpenAI/Codex art spend; gate package installs, Cloudflare Quick Tunnels (`game_studio_share`), and public `gh` GitHub Pages pushes (`game_studio_publish`) with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Verify Node.js, `npm`, Chrome/Edge (for `game_studio_playtest`), and optional `gh` / `cloudflared` availability before installing**
3. **Install `@zseven-w/dsh-game-studio` or follow `INSTALL.md` for DeepSeek Harness, Codex Desktop, Claude Desktop/Code, or Antigravity MCP registration**
4. **Start from the 2D top-down or 3D Three.js voxel template, defining `window.__autoplay` for non-arrow-key games so `game_studio_playtest` exercises the real loop**
5. **Require explicit cost-approval review before `game_studio_generate_asset`, and use `game_studio_restore_version` if an edit regresses playability**
6. **Export offline HTML (`game_studio_export`) or `<4 MB` WeChat Mini Games (`game_studio_export_wechat`), and gate installs, paid AI art, `game_studio_share` tunnels, and `game_studio_publish` GitHub Pages pushes with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
