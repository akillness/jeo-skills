---
name: mirabase
description: >
  Operate mirabase/mirabase, the Apache-2.0 Agentic Dropbox platform ('Files in, memory out') where people and AI agents share files, knowledge, and scoped memory via `@mirabase/sdk`, Python wheels, Go/multi-arch binaries, MCP server integration, and Docker Compose (`compose.quickstart.yml`, `compose.gpu.yml`). Use when planning a Mirabase deployment, inspecting `architecture.modules.json` / `AGENTS.md` / `SECURITY.md`, or wiring scoped agent memory/file sharing. Do not use for local Obsidian/Markdown vaults (route to obsidian-second-brain or llm-wiki) or pure local file vector search (route to memsearch or zvec-grep). Triggers on: mirabase, @mirabase/sdk, agentic dropbox, files in memory out, mirabase mcp.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream provides an Apache-2.0 TypeScript/Python/Go Agentic Dropbox with Docker Compose, @mirabase/sdk, MCP server, and SHA256SUMS releases.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/mirabase/mirabase
  upstream_commit: a51800d11944ee7afeca0238a9fc394b196a8b82
  pinned_at: "2026-12-13"
---
# Mirabase (`mirabase/mirabase`)

Source-pinned operator guide for `mirabase/mirabase` (`Apache-2.0`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate mirabase/mirabase, the Apache-2.0 Agentic Dropbox platform ('Files in, memory out') where people and AI agents share files, knowledge, and scoped memory via `@mirabase/sdk`, Python wheels, Go/multi-arch binaries, MCP server integration, and Docker Compose (`compose.quickstart.yml`, `compose.gpu.yml`). Use when planning a Mirabase deployment, inspecting `architecture.modules.json` / `AGENTS.md` / `SECURITY.md`, or wiring scoped agent memory/file sharing. Do not use for local Obsidian/Markdown vaults (route to obsidian-second-brain or llm-wiki) or pure local file vector search (route to memsearch or zvec-grep). Triggers on: mirabase, @mirabase/sdk, agentic dropbox, files in memory out, mirabase mcp.
- **Boundary**: Review `SECURITY.md` access controls first, verify release `SHA256SUMS`, and gate Docker Compose stack launches, SDK installs, MCP registration, and uploading private files to shared/hosted workspaces with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Read `SECURITY.md`, `AGENTS.md`, `.env.example`, and `architecture.modules.json` before configuring workspaces or agents**
3. **Inspect `compose.quickstart.yml` vs `compose.gpu.yml` and local Docker/Node/Python prerequisites**
4. **Configure least-privilege workspace/context scopes so each agent receives only authorized files and memory**
5. **Verify release binary/SDK artifacts against `mirabase_*_SHA256SUMS` or npm/PyPI provenance before installing**
6. **Gate `docker compose up`, `@mirabase/sdk` / pip installs, MCP server registration, and sensitive file ingestion with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
