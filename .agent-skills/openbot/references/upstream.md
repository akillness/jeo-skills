# OpenBot Upstream Reference

- **Repository**: <https://github.com/CopilotKit/openbot>
- **Pinned Commit**: `396ae50995f82e5919a21285ab37a74cd205fdfe` (`2026-12-20`, `v1.3.1`)
- **License**: `MIT` (application template © CopilotKit); CopilotKit Intelligence is separately licensed
- **Primary Interface**: `hybrid`

## Installation & Setup Channels

- **Laptop desktop app**: macOS (Apple silicon / Intel DMG) and Windows x64 installer (bundles frontend + Docker backend + free local Intelligence license setup)
- **Source checkout**: `bun@1.4.5` + Docker Compose; run `bash scripts/start.sh` / `bash scripts/stop.sh` for the full stack (`bun run dev` only against an already-running server)
- **Kubernetes Helm charts**: `openbot-bundle` (OpenBot + Intelligence together) or `openbot` (pointed at existing Intelligence); opt out of default CopilotKit management agent with `--set openbot.management.enabled=false`, and disable embeddings on arm64 nodes with `--set intelligence.embeddings.enabled=false`
- **Dev & API checks**: `bun run format:check && bun run lint && bun run typecheck && bun run test && bun run build`; regenerate clients after `api/openapi/` edits with `bun run api:generate`

## Key Architecture & Concepts

- **Three-Part Architecture**: Frontends (Mac, Windows, web, iOS, Android, Slack, Teams; UI `:3010`), backend (Hono API/gateway `:3001`, `agent-computer :4100`, `supervisor :4500`, PostgreSQL `:5432`, S3-compatible `object-storage`), and CopilotKit Intelligence (durable threads, memory, Automatic Learning, governance).
- **AG-UI Multi-Framework Connectivity & MCP**: Connects built-in Bots and external agents over AG-UI (`agent-claude-sdk`, `agent-langgraph-ts`, `agent-langgraph-agui`, `agent-adk`, `agent-crewai`, `agent-pydantic-ai`, `agent-mastra`, `agent-agno`, `agent-strands`, `agent-microsoft`, etc.), MCP tool hubs, and external secret vaults (1Password, HashiCorp Vault, AWS Secrets Manager).
- **Security, Isolation & Upgrades**: Keep `OPENBOT_SINGLE_USER=true` / `singleUser: true` on `127.0.0.1` only; prefer `openbot.computers.mode=sandbox` or `COMPUTER_SUPERVISOR_URL` over `sharedModeAcknowledged=true` for multi-user clusters; keep `agent-computer` (`:4100`) on loopback behind `:3001`; never set `AGENT_COMPUTER_ALLOW_PRIVATE_HOSTS` in production (use `AGENT_ENDPOINT_ALLOWED_HOSTS`); set `OPENBOT_BUG_REPORTS=off` and `OPENBOT_UPDATE_CHECK=off` on private/air-gapped installs; back up PostgreSQL before upgrades (`release-policy.json` marks migrations `rollbackCompatible: false`).
- **Boundaries**: Route local Electron chat-room bot teams with per-bot VMs to `openmausbot`, lightweight agent-company control planes to `paperclip`, and raw cross-vendor A2A protocol wiring to `a2a-protocol`.
