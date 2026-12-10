---
name: gembridge
description: >
  Operate mingzi206-gh/GemBridge, a Python 3.11+ local Remote MCP server (/mcp, Streamable HTTP 2025-11-25, OAuth 2.1 PKCE + 2-minute pairing codes + Bearer) and async task gateway (/v1/*, /jobs) that bridges cloud AI web clients (Gemini Web, Claude Web) and desktop IDEs to local repositories over HTTPS (Tailscale Funnel or cloudflared) with a loopback-only /ui Control Center, Local MCP Hub, SQLite WAL+FTS5 shared memory, and automatic pre-mutation file snapshots. Use when running uvx gembridge up, pairing cloud web clients, switching permission profiles (--read-only / --standard / Power), or inspecting gembridge doctor/service. Do not use for mobile Google AI Studio cookie proxying (route to gggateway) or multi-provider LLM API routing (route to amrouter). Triggers on: gembridge, uvx gembridge, cloud ai local repo mcp, gemini web mcp, claude web mcp, remote mcp bridge.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream requires Python 3.11+ (starlette, uvicorn) and Tailscale Funnel or cloudflared for HTTPS exposure.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/mingzi206-gh/GemBridge
  upstream_commit: 2d61eef5aedc3d4ba3320895c675a1fcb8925c4d
  pinned_at: "2026-12-10"
---
# GemBridge (`mingzi206-gh/GemBridge`)

Source-pinned operator guide for `mingzi206-gh/GemBridge` (MIT), providing verified workflows for bridging cloud AI clients to local repositories via OAuth 2.1 Remote MCP, Local MCP Hub, and loopback control center checks.

## When to use this skill

- Operate mingzi206-gh/GemBridge, a Python 3.11+ local Remote MCP server (/mcp, Streamable HTTP 2025-11-25, OAuth 2.1 PKCE + 2-minute pairing codes + Bearer) and async task gateway (/v1/*, /jobs) that bridges cloud AI web clients (Gemini Web, Claude Web) and desktop IDEs to local repositories over HTTPS (Tailscale Funnel or cloudflared) with a loopback-only /ui Control Center, Local MCP Hub, SQLite WAL+FTS5 shared memory, and automatic pre-mutation file snapshots. Use when running uvx gembridge up, pairing cloud web clients, switching permission profiles (--read-only / --standard / Power), or inspecting gembridge doctor/service. Do not use for mobile Google AI Studio cookie proxying (route to gggateway) or multi-provider LLM API routing (route to amrouter). Triggers on: gembridge, uvx gembridge, cloud ai local repo mcp, gemini web mcp, claude web mcp, remote mcp bridge.
- Boundary: Confirm the target workspace folder and security profile (`--read-only`, `--standard`, or Power mode) before starting the gateway; prefer 2-minute one-time pairing codes (`gembridge pair`) over pasting master `TASK_GATEWAY_TOKEN`; keep `/ui` loopback-only (`127.0.0.1:8787/ui`); gate package installs, HTTPS tunnel exposure, and `gembridge service install` with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Confirm Python 3.11+, `uvx`/`pip`, and an HTTPS tunnel (`tailscale` Funnel or `cloudflared`), and explicitly confirm the `--workspace` path and security profile (`--read-only` 15 tools, `--standard` 22 allowlisted tools without shell, or default Power 24 tools)**
3. **Launch or check GemBridge using scoped non-destructive flags:**
   - Ephemeral quickstart: `uvx gembridge up --workspace /path/to/repo --read-only` (or `--standard`)
   - Persistent install: `pip install gembridge` followed by `gembridge doctor --json` and `gembridge status`
4. **Authenticate OAuth 2.1 web clients using `gembridge pair --json` (2-minute single-use `XXXX-XXXX` code) or `gembridge token` (copies `TASK_GATEWAY_TOKEN` to clipboard without printing it)**
5. **Manage workspaces, MCP Hub imports, snapshots/rollbacks, and profile switches through the loopback-only Control Center (`gembridge ui` at `http://127.0.0.1:8787/ui`)**
6. **Use `gembridge stop`, `gembridge restart`, `gembridge rotate-token`, or `gembridge service status` as needed; never run `gembridge service install` from an ephemeral `uvx` cache**
7. **Gate `uvx`/`pip` installs, HTTPS tunnel creation, OS service registration, and `Power` mode execution with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
