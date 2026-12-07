---
name: gora
description: >
  Operate coytx/gora, a self-hosted multi-agent AI team workspace shipping an Electron desktop app, headless Node/SQLite server, web client, and Android client. Use when coordinating parallel coding agents across Claude Code, Codex, Cursor, OpenCode, Qwen, Kimi, ACP agents, and OpenAI-compatible endpoints in isolated git worktrees, or deploying the self-hosted Gora server via Docker Compose over SSH/VPN/TLS. Do not use for lightweight terminal-only git worktree scripts (route to project-session-manager). Triggers on: gora, coytx gora, self-hosted ai team, gora server, gora desktop, multi-provider agent workspace.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream runs Electron desktop (Node.js/npm), headless Docker server, web client, and Android builds.
license: AGPL-3.0
metadata:
  version: "1.0.0"
  source: https://github.com/coytx/gora
  upstream_commit: cb4a6e6109555dd7529862aa3d73e0b1dfa1c996
  pinned_at: "2026-12-05"
---
# Gora (`coytx/gora`)

Source-pinned operator guide for `coytx/gora` (AGPL-3.0), providing verified setup workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate coytx/gora, a self-hosted multi-agent AI team workspace shipping an Electron desktop app, headless Node/SQLite server, web client, and Android client. Use when coordinating parallel coding agents across Claude Code, Codex, Cursor, OpenCode, Qwen, Kimi, ACP agents, and OpenAI-compatible endpoints in isolated git worktrees, or deploying the self-hosted Gora server via Docker Compose over SSH/VPN/TLS. Do not use for lightweight terminal-only git worktree scripts (route to project-session-manager). Triggers on: gora, coytx gora, self-hosted ai team, gora server, gora desktop, multi-provider agent workspace.
- Boundary: Gate native dependency rebuilds (`npm install`), binary downloads (`npm run claude:download`), Docker server deployment, secret generation (`gora-server.env`), and Android APK builds with explicit user confirmation. Note AGPL-3.0-only licensing.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Review license terms (`AGPL-3.0-only` / `COMMERCIAL.md`) and choose target surface: Electron desktop, headless Docker server, web, or Android**
3. **For desktop local run, clone `coytx/gora`, run `npm install` (rebuilds `better-sqlite3` and `node-pty`), and start with `npm run dev`**
4. **For headless self-hosting, prepare `$GORA_DATA_DIR/{profile,files,vault-staging,secrets}` with a mode-`0600` `gora-server.env` holding `GORA_PAIR_INTERNAL_SECRET`**
5. **Build and start the container via `docker build -f deploy/server/Dockerfile -t gora-server:local .` and `deploy/installer/compose.universal.yml`**
6. **Connect clients over SSH tunnel, VPN, or TLS rather than exposing unencrypted server ports publicly**
7. **Gate binary downloads (`npm run claude:download`), Docker daemon launches, and secret writes with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
