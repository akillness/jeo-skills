---
name: rpocket-agentower
description: >
  Operate mddark826/rpocket-agentower, a community-driven control bot and dispatch gateway for managing autonomous agents across Telegram and Discord chat interfaces. Use when bridging chat commands to coding agents, routing inbound user requests to specialized worker bots, or streaming agent execution logs into chat channels. Do not use for automated spam or unmonitored mass messaging. Triggers on: rpocket, agentower, chat control bot, telegram agent bot, discord agent dispatcher, mddark826.
allowed-tools: Read Glob Grep Bash
compatibility: Node.js / Python, Telegram Bot API, Discord API. Preflight runs offline in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/mddark826/rpocket-agentower
  upstream_commit: bbf39f5089a714e632dd5738cc41a83542f95f25
  pinned_at: "2026-11-28"
---
# Rpocket Agentower (`mddark826/rpocket-agentower`)

Source-pinned operator guide for `mddark826/rpocket-agentower` (MIT), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate mddark826/rpocket-agentower, a community-driven control bot and dispatch gateway for managing autonomous agents across Telegram and Discord chat interfaces. Use when bridging chat commands to coding agents, routing inbound user requests to specialized worker bots, or streaming agent execution logs into chat channels. Do not use for automated spam or unmonitored mass messaging. Triggers on: rpocket, agentower, chat control bot, telegram agent bot, discord agent dispatcher, mddark826.
- Triggers on: rpocket, agentower, telegram-bot, discord-bot, chat-control, agent-dispatch.
- Route out where appropriate to specialized ecosystem tools.

## Instructions

1. **Run offline preflight first** to confirm tool availability and pinned file integrity:
   ```bash
   python3 scripts/preflight.py --json
   ```

2. **Verify installation channels & environment prerequisites**:
   - Official repository: `git clone https://github.com/mddark826/rpocket-agentower`
   - Upstream commit pin: `bbf39f5089a714e632dd5738cc41a83542f95f25` (2026-11-28)
   - Upstream license: `MIT`

3. **Execute verified workflows & operations**:
   - Follow verified operator patterns documented in [references/upstream.md](references/upstream.md).
   - Maintain strict boundaries: verify sensitive mutations, respect credential boundaries, and isolate production environments.

4. **Gate sensitive mutating operations & respect boundaries**:
   - Gate mutating and external API publishing actions with explicit confirmation.
   - Never expose API tokens, credentials, or private data across unauthenticated endpoints.

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
