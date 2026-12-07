---
name: game-anything
description: >
  Operate HKUDS/Game-Anything, an agent-native gaming platform and CLI harness (ga / harness/cli/ga.mjs) that turns any learning topic into an interactive game where players and AI agents share rules, seeds, and rewards. Use when scaffolding educational games from genre templates or style packs, installing the Game-Anything harness into Claude Code/Codex/Gemini workspaces, running six-check game validation, or publishing to GameHub. Do not use for standalone Unity/Three.js AAA game engine pipelines (route to unity-skills or threejs-game-skills). Triggers on: game-anything, HKUDS Game-Anything, play games learn anything, AGX gamehub, ga.mjs, agent-native learning game.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream requires Node.js 20.10+ and Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/HKUDS/Game-Anything
  upstream_commit: 61b25df648cae1029d3f5d449dd5be3c3eee578e
  pinned_at: "2026-12-07"
---
# Game-Anything (`HKUDS/Game-Anything`)

Source-pinned operator guide for `HKUDS/Game-Anything` (MIT), providing verified setup workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate HKUDS/Game-Anything, an agent-native gaming platform and CLI harness (ga / harness/cli/ga.mjs) that turns any learning topic into an interactive game where players and AI agents share rules, seeds, and rewards. Use when scaffolding educational games from genre templates or style packs, installing the Game-Anything harness into Claude Code/Codex/Gemini workspaces, running six-check game validation, or publishing to GameHub. Do not use for standalone Unity/Three.js AAA game engine pipelines (route to unity-skills or threejs-game-skills). Triggers on: game-anything, HKUDS Game-Anything, play games learn anything, AGX gamehub, ga.mjs, agent-native learning game.
- Boundary: Gate npm installs, workspace installer scripts (`scripts/install.sh`), game server launches, and GameHub PR submissions with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Inspect Node.js (20.10+) and Python (3.10+) availability before cloning `HKUDS/Game-Anything`**
3. **Install dependencies and verify the CLI entrypoint: `npm install && node harness/cli/ga.mjs --help`**
4. **Scaffold or inspect a learning game using `harness/kits/genre-templates` and `harness/kits/style-packs`**
5. **Attach to an isolated coding-agent workspace on demand with `bash scripts/install.sh <workspace> --claude` (or `--codex` / `--gemini`)**
6. **Validate deterministic gameplay rules, seeds, and six-check quality criteria before opening a GameHub PR**
7. **Gate dependency installs, local preview servers, and external PR submissions with explicit user approval**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
