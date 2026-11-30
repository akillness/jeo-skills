# Upstream Provenance: `mlksbry16-prog/memochka-telegram-bot`

- **Repository**: <https://github.com/mlksbry16-prog/memochka-telegram-bot>
- **Pinned Commit**: `dfaf1ba9d3634fadc37d870c1c5be950b9014f82` (`2026-11-30`)
- **License**: `MIT`
- **Primary Interface**: `service`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/mlksbry16-prog/memochka-telegram-bot`
- Check out pinned revision: `git checkout dfaf1ba9d3634fadc37d870c1c5be950b9014f82`
- Required tools: python3, powershell

## Key Architecture & Concepts

- **Core Capability**: Operate mlksbry16-prog/memochka-telegram-bot, a personality-driven Telegram AI chat companion with persistent memory, local memes and reactions for friendly group chats. Use when deploying a memory-bearing group chat persona, configuring recall and reaction behavior, or reviewing conversation memory boundaries. Do not use for unsolicited DMs, impersonation of real people, or storing sensitive personal data without consent. Triggers on: memochka, telegram ai companion, chat bot with memory, mlksbry16.
- **Environment Prerequisites**: Python Telegram bot with PowerShell 5.1+ installer on Windows. Preflight runs offline in Python 3.10+.
- **Verified Operator Boundaries**: Gate all write and network mutating commands with user review.
- **Audit Note**: Pinned MIT LICENSE. Memory feature is bot-side recall; no upstream runtime or model weights are bundled.

## Boundaries & Cross-Routing

- Gate full build export commands and remote asset publishing with user confirmation.
- Respect credential isolation: keep API keys in environment variables or vaults.
