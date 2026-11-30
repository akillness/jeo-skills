# Upstream Provenance: `shravanxx/signal-ai-chatbot`

- **Repository**: <https://github.com/shravanxx/signal-ai-chatbot>
- **Pinned Commit**: `7f7c3ac21987409b5d9ed527d10383d1ba100013` (`2026-11-30`)
- **License**: `NOASSERTION`
- **Primary Interface**: `service`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/shravanxx/signal-ai-chatbot`
- Check out pinned revision: `git checkout 7f7c3ac21987409b5d9ed527d10383d1ba100013`
- Required tools: python3, powershell

## Key Architecture & Concepts

- **Core Capability**: Operate shravanxx/signal-ai-chatbot, a community-driven AI chatbot companion with feature-rich conversational responses (upstream documentation names Discord and Telegram transports). Use when deploying a community chat companion, configuring bot commands and moderation boundaries, or integrating an LLM into group chat. Do not use for unsolicited mass messaging, spam or impersonation, and do not assume native Signal transport without verifying upstream support. Triggers on: signal ai chatbot, ai chat companion, discord telegram bot, shravanxx.
- **Environment Prerequisites**: Python chat bot with PowerShell 5.1+ installer on Windows. Preflight runs offline in Python 3.10+.
- **Verified Operator Boundaries**: Gate all write and network mutating commands with user review.
- **Audit Note**: No LICENSE file at pinned commit; NOASSERTION. Repo name says Signal but README documents Discord/Telegram — verify before use.

## Boundaries & Cross-Routing

- Gate full build export commands and remote asset publishing with user confirmation.
- Respect credential isolation: keep API keys in environment variables or vaults.
