# Upstream Provenance: `Clasponpierce/pokerwise-ai-trainer`

- **Repository**: <https://github.com/Clasponpierce/pokerwise-ai-trainer>
- **Pinned Commit**: `5ae581a85551642328a30d7f53decb695f6c2258` (`2026-11-30`)
- **License**: `MIT`
- **Primary Interface**: `desktop`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/Clasponpierce/pokerwise-ai-trainer`
- Check out pinned revision: `git checkout 5ae581a85551642328a30d7f53decb695f6c2258`
- Required tools: node, npm

## Key Architecture & Concepts

- **Core Capability**: Operate Clasponpierce/pokerwise-ai-trainer (Riverwise), a free local AI poker coach for Windows, macOS and Linux that answers questions about your own hand histories offline after a session. Use for post-session hand-history review, leak identification by position (for example why you lose from the small blind), and per-100-hand loss breakdowns with a local model. Do not use for real-money gambling advice, guaranteed-profit claims, or general statistics work (route to data-analysis). Triggers on: pokerwise, riverwise, ai poker coach, poker hand history analyzer, small blind leaks, Clasponpierce.
- **Environment Prerequisites**: Node.js / npm, Windows, macOS and Linux desktop. Preflight runs offline in Python 3.10+.
- **Verified Operator Boundaries**: Gate all write and network mutating commands with user review.
- **Audit Note**: README brands the tool as Riverwise; the pinned MIT LICENSE is authoritative. Desktop releases are on-demand.

## Boundaries & Cross-Routing

- Gate full build export commands and remote asset publishing with user confirmation.
- Respect credential isolation: keep API keys in environment variables or vaults.
