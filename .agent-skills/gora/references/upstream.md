# Upstream Provenance: `coytx/gora`

- **Repository**: <https://github.com/coytx/gora>
- **Pinned Commit**: `cb4a6e6109555dd7529862aa3d73e0b1dfa1c996` (`2026-12-05`)
- **License**: `AGPL-3.0`
- **Primary Interface**: `desktop`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/coytx/gora.git`
- Desktop dev build: `npm install && npm run dev` (optional: `npm run claude:download`)
- Self-hosted server: `docker build -f deploy/server/Dockerfile -t gora-server:local .` and `docker compose -p gora -f deploy/installer/compose.universal.yml up -d`
- Supported runtimes/tools: node, npm, docker

## Key Architecture & Concepts

- **Multi-Provider Agent Hub**: Runs Claude Code, Codex, Cursor, OpenCode, Qwen, Kimi, custom ACP agents, and OpenAI-compatible local/remote endpoints from one workspace.
- **Isolated Git Worktrees & Re-Attachable Turns**: Parallel tasks operate in isolated project copies and continue running when the desktop window closes.
- **Self-Hosted Node + SQLite Architecture**: Desktop, web, and Android clients connect via tRPC over SSH tunnel, VPN, or TLS while keeping code, vault, and credentials on your own machine.
- **Dual Licensing Notice**: Open-source licensed under `AGPL-3.0-only` with separate commercial licensing noted in upstream `COMMERCIAL.md`.
- **Safe Operation**: Verified offline preflight validation (`scripts/preflight.py --json`) with SHA-256 file integrity digests; no upstream code is vendored.
- **Boundaries**: Gate native dependency rebuilds (`npm install`), binary downloads (`npm run claude:download`), Docker server deployment, secret generation (`gora-server.env`), and Android APK builds with explicit user confirmation. Note AGPL-3.0-only licensing.
