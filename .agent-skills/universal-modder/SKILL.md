---
name: universal-modder
description: >
  Operate rehan-remade/universal-modder, an MIT suite of agent skills, shared knowledge/ field notes, fal MCP integration, and the um CLI for creating and testing mods on PC games you legally own (recon, reverse engineering, fal/ComfyUI 2D/3D/audio generation, in-game verification, and showcase clips). Use when installing universal-modder plugins or um CLI, storing asset keys with um fal key set, or structuring a single-player/local game mod workflow. Do not use for online multiplayer cheating, anti-cheat bypass, or standalone machine-code decompilation (route binary RE to zword). Triggers on: universal-modder, rehan-remade universal-modder, um CLI, mod PC game AI, um fal key set.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream uses Python 3.10+, uv/pipx, Git, ffmpeg, and optional Blender/ComfyUI/fal.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/rehan-remade/universal-modder
  upstream_commit: a34eae75732d7fd5e7810abde188063e72829525
  pinned_at: "2026-12-10"
---
# Universal Modder (`rehan-remade/universal-modder`)

Source-pinned operator guide for `rehan-remade/universal-modder` (MIT), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate rehan-remade/universal-modder, an MIT suite of agent skills, shared knowledge/ field notes, fal MCP integration, and the um CLI for creating and testing mods on PC games you legally own (recon, reverse engineering, fal/ComfyUI 2D/3D/audio generation, in-game verification, and showcase clips). Use when installing universal-modder plugins or um CLI, storing asset keys with um fal key set, or structuring a single-player/local game mod workflow. Do not use for online multiplayer cheating, anti-cheat bypass, or standalone machine-code decompilation (route binary RE to zword). Triggers on: universal-modder, rehan-remade universal-modder, um CLI, mod PC game AI, um fal key set.
- Boundary: Mod only legally owned local/offline/private-server games (never multiplayer cheats or anti-cheat/DRM bypass); store keys via `um fal key set` without echoing secrets; warn on paid fal/Sprixen/Voidless credits; gate CLI/plugin installs, game file edits, and paid asset API calls with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Confirm ownership and strictly offline/single-player/authorized scope before inspecting or modding any game directory**
3. **Verify Git, Python 3.10+, `uv`, `ffmpeg`, and optional Blender before installing the `um` CLI (`uv tool install git+https://github.com/rehan-remade/universal-modder`) or agent plugin**
4. **Store API credentials securely via `um fal key set` (desktop keyring / `0600` `~/.secrets/fal-key`) instead of printing keys in shell profiles or logs; prefer local `um comfy` when avoiding paid cloud credits**
5. **Consult `knowledge/INDEX.md` field notes first, keep backups of original game files before patching, and verify mods in-game**
6. **Gate plugin/`um` installs, game-directory file modifications, and paid `fal`/Sprixen/Voidless asset calls with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
