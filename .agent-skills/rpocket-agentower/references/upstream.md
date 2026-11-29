# Upstream Provenance: `mddark826/rpocket-agentower`

- **Repository**: <https://github.com/mddark826/rpocket-agentower>
- **Pinned Commit**: `bbf39f5089a714e632dd5738cc41a83542f95f25` (`2026-11-28`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/mddark826/rpocket-agentower`
- Check out pinned revision: `git checkout bbf39f5089a714e632dd5738cc41a83542f95f25`
- Required tools: python3, node

## Key Architecture & Concepts

- **Core Capability**: Operate mddark826/rpocket-agentower, a community-driven control bot and dispatch gateway for managing autonomous agents across Telegram and Discord chat interfaces. Use when bridging chat commands to coding agents, routing inbound user requests to specialized worker bots, or streaming agent execution logs into chat channels. Do not use for automated spam or unmonitored mass messaging. Triggers on: rpocket, agentower, chat control bot, telegram agent bot, discord agent dispatcher, mddark826.
- **Environment Prerequisites**: Node.js / Python, Telegram Bot API, Discord API. Preflight runs offline in Python 3.10+.
- **Verified Operator Boundaries**: Gate all write and network mutating commands with user review.

## Boundaries & Cross-Routing

- Gate full build export commands and remote asset publishing with user confirmation.
- Respect credential isolation: keep API keys in environment variables or vaults.
