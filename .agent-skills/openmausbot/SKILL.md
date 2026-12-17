---
name: openmausbot
description: >
  Operate milind-soni/OpenMausBot (Apache-2.0, also known as MausBot / formerly OpenGrokBot), a local-first open-source team-of-AI-bots chat desktop app (Electron + React 19 + TypeScript) where each sidebar contact runs a real Claude or Codex agent with its own personality, model, VM/cloud computer, and connected apps with human approval gates. Use when evaluating, building, configuring, or operating OpenMausBot releases, `compose.yaml`, `DESIGN.md`, or `SECURITY.md` boundaries. Do not use for terminal-only coding agent multiplexing (route to herdr) or raw OS accessibility clicking (route to agent-desktop). Triggers on: openmausbot, mausbot, opengrokbot, chat room ai bots vm, grok bot alternative.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream is a TypeScript/React 19/Electron local-first multi-bot desktop app + server/VM runtime for macOS, Windows, and Linux.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/milind-soni/OpenMausBot
  upstream_commit: e8f40c36a8982ce40eb7bbd4d2621d98a1873a41
  pinned_at: "2026-12-17"
---
# OpenMausBot (`milind-soni/OpenMausBot`)

Source-pinned operator guide for `milind-soni/OpenMausBot` (`Apache-2.0`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate milind-soni/OpenMausBot (Apache-2.0, also known as MausBot / formerly OpenGrokBot), a local-first open-source team-of-AI-bots chat desktop app (Electron + React 19 + TypeScript) where each sidebar contact runs a real Claude or Codex agent with its own personality, model, VM/cloud computer, and connected apps with human approval gates. Use when evaluating, building, configuring, or operating OpenMausBot releases, `compose.yaml`, `DESIGN.md`, or `SECURITY.md` boundaries. Do not use for terminal-only coding agent multiplexing (route to herdr) or raw OS accessibility clicking (route to agent-desktop). Triggers on: openmausbot, mausbot, opengrokbot, chat room ai bots vm, grok bot alternative.
- **License & Boundary**: `Apache-2.0`; keep zero upstream Electron binaries, TypeScript source, or preview assets vendored in `jeo-skills`. Review `SECURITY.md` and `DESIGN.md` before connecting OAuth apps, cloud VMs, or local Claude/Codex credentials; treat sponsor links (`boat.dev`, `modelgo.ai`) as optional external services and gate downloads, Docker Compose launches, and bot tool approvals with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Review `DESIGN.md` and `SECURITY.md` before connecting local Claude/Codex runtimes, external connectors, or bot virtual machines**
3. **Choose between signed release installers (macOS `.dmg`, Windows `.exe`, Ubuntu `.deb`/AppImage, Fedora `.rpm`) or local source/Docker workflow (`pnpm`, `compose.yaml`, `Dockerfile`)**
4. **Configure per-bot approval boundaries so sensitive actions (email drafts, repo writes, cloud purchases, app connectors) require explicit human confirmation in chat**
5. **Keep API keys, OAuth tokens, and `.env` secrets local-only (never committed) and keep optional sponsor/inference links (`boat.dev`, `modelgo.ai`) strictly opt-in**
6. **Gate installer downloads, `git clone`, `pnpm install`, `docker compose up`, VM provisioning, and external app connector authorizations with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
