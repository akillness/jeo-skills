---
name: openbot
description: >
  Operate CopilotKit/openbot (MIT application template; CopilotKit Intelligence separately licensed), the self-hostable enterprise AI coworker workspace built on CopilotKit, AG-UI, and MCP across desktop (Mac/Windows), web, mobile, Slack/Teams, Docker Compose, and Kubernetes Helm charts (openbot-bundle / openbot) with pluggable agent harnesses (Claude Agent SDK, LangGraph, Google ADK, CrewAI, Pydantic AI, Mastra, Agno, Strands), isolated Bot computers, approvals, and /api/v2 governance. Use when deploying OpenBot locally (scripts/start.sh, docker-compose.yml) or on Kubernetes, connecting AG-UI agents or MCP tools, or enforcing security/licensing boundaries. Do not use for local Electron chat-room bot teams with per-bot VMs (route to openmausbot), lightweight agent-company control planes (route to paperclip), or raw cross-vendor A2A protocol wiring (route to a2a-protocol). Triggers on: openbot, copilotkit openbot, ag-ui workspace, openbot-bundle helm, self-hosted ai coworker workspace.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream runs via desktop app (macOS/Windows), source checkout (Bun 1.4.5 + Docker Compose), or Kubernetes Helm charts (kubectl + helm + PostgreSQL + default StorageClass) paired with a local, trial, or production CopilotKit Intelligence license.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/CopilotKit/openbot
  upstream_commit: 396ae50995f82e5919a21285ab37a74cd205fdfe
  pinned_at: "2026-12-20"
---
# OpenBot (`CopilotKit/openbot`)

Source-pinned operator guide for `CopilotKit/openbot` (`MIT` app template; CopilotKit Intelligence separately licensed), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate CopilotKit/openbot (MIT application template; CopilotKit Intelligence separately licensed), the self-hostable enterprise AI coworker workspace built on CopilotKit, AG-UI, and MCP across desktop (Mac/Windows), web, mobile, Slack/Teams, Docker Compose, and Kubernetes Helm charts (openbot-bundle / openbot) with pluggable agent harnesses (Claude Agent SDK, LangGraph, Google ADK, CrewAI, Pydantic AI, Mastra, Agno, Strands), isolated Bot computers, approvals, and /api/v2 governance. Use when deploying OpenBot locally (scripts/start.sh, docker-compose.yml) or on Kubernetes, connecting AG-UI agents or MCP tools, or enforcing security/licensing boundaries. Do not use for local Electron chat-room bot teams with per-bot VMs (route to openmausbot), lightweight agent-company control planes (route to paperclip), or raw cross-vendor A2A protocol wiring (route to a2a-protocol). Triggers on: openbot, copilotkit openbot, ag-ui workspace, openbot-bundle helm, self-hosted ai coworker workspace.
- **License & Boundary**: `MIT` application template © CopilotKit, while **CopilotKit Intelligence** (durable threads, memory, Automatic Learning, governance) is separately licensed (free local license for personal laptop use, trial license for Kubernetes eval, production license / OpenBot for Business beyond evaluation); keep zero upstream source, images, Helm charts, or secrets vendored in `jeo-skills`.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Clarify licensing and deployment scope before installing: OpenBot app source is MIT while CopilotKit Intelligence requires a free local, trial, or production license; note Helm charts enable CopilotKit management in `openbot-system` by default (opt out with `--set openbot.management.enabled=false` and set `OPENBOT_BUG_REPORTS=off` / `OPENBOT_UPDATE_CHECK=off` on private installs)**
3. **Enforce auth, computer isolation, and loopback boundaries: keep `OPENBOT_SINGLE_USER=true` / Helm `singleUser: true` strictly on `127.0.0.1` (grants admin without sign-in), use `openbot.computers.mode=sandbox` or `COMPUTER_SUPERVISOR_URL` instead of `sharedModeAcknowledged=true` for multi-user environments, keep `agent-computer` (`:4100`) on loopback behind the `:3001` gateway, and never enable `AGENT_COMPUTER_ALLOW_PRIVATE_HOSTS` in production (use `AGENT_ENDPOINT_ALLOWED_HOSTS` instead)**
4. **Store secrets only via encrypted `/admin/credentials` or external vaults (1Password, HashiCorp Vault, AWS Secrets Manager) — never commit `openbot-values.yaml`, `.env`, or credentials in tenant YAML; back up PostgreSQL before upgrades because DB migrations (`release-policy.json`) are `rollbackCompatible: false`**
5. **Follow source development and API contracts: use `bash scripts/start.sh` / `scripts/stop.sh` for the full Docker + Bun 1.4.5 stack (`bun run dev` only against an already-running server), call only `/api/v2` endpoints, run `bun run api:generate` after OpenAPI edits under `api/openapi/`, and verify with `bun run format:check && bun run lint && bun run typecheck && bun run test && bun run build`**
6. **Gate repository clones, desktop DMG/EXE installs, Docker Compose launches, Helm/kubectl cluster deploys, OAuth/credential edits, and live Bot tool approvals with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
