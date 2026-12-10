# Upstream Provenance: `mingzi206-gh/GemBridge`

- **Repository**: <https://github.com/mingzi206-gh/GemBridge>
- **Pinned Commit**: `2d61eef5aedc3d4ba3320895c675a1fcb8925c4d` (`2026-12-10`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Ephemeral launch: `uvx gembridge up --workspace /path/to/your/code [--standard|--read-only]`
- Persistent install (required for `gembridge service install`): `pip install gembridge` or `uv tool install gembridge`
- Diagnostics & lifecycle: `gembridge doctor`, `gembridge status`, `gembridge pair`, `gembridge token`, `gembridge rotate-token`, `gembridge ui`, `gembridge stop`, `gembridge restart`

## Key Architecture & Concepts

- **Remote MCP (`/mcp`) & Async Gateway (`/v1/*`, `/jobs`)**: Minimal two-dependency server (`starlette`, `uvicorn` on Python 3.11+) supporting Streamable HTTP (`2025-11-25`), OAuth 2.1 (PKCE S256, DCR, 2-minute `XXXX-XXXX` pairing codes), Bearer auth, atomic `files_patch` with `verify` + `rollback_on_fail`, and Tailscale Funnel / `cloudflared` HTTPS exposure.
- **Local MCP Hub & Shared Memory**: Bridges existing local `stdio` MCP servers (promoting slow >40s calls into async `hub_*` jobs), provides SQLite WAL + FTS5 memory (`memory_manage`), multi-agent coordination (`collab_board`), and automatic pre-mutation file snapshots.
- **Loopback Control Center (`/ui`)**: Serves `http://127.0.0.1:8787/ui` exclusively on loopback (returning `404` on proxied requests), isolating `~/.local-agent-gateway`, `.env`, `.ssh`, and private keys.
- **Boundaries**: Always confirm workspace path and permission profile first; use `gembridge pair` instead of pasting master tokens; gate installs, tunnel exposure, and OS service installation with explicit user confirmation.
