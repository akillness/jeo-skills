# Upstream Provenance: `Agenord/crypto-ai-trading-bot`

- **Repository**: <https://github.com/Agenord/crypto-ai-trading-bot>
- **Pinned Commit**: `3e62b3274ed997a9aa2c92b96abeaaa4225e2676` (`2026-11-28`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/Agenord/crypto-ai-trading-bot`
- Check out pinned revision: `git checkout 3e62b3274ed997a9aa2c92b96abeaaa4225e2676`
- Required tools: python3

## Key Architecture & Concepts

- **Core Capability**: Operate Agenord/crypto-ai-trading-bot, a community-driven cryptocurrency algorithmic trading bot featuring real-time market data analysis, technical indicators, and automated portfolio rebalancing. Use when backtesting trading strategies across historical orderbooks, simulating risk-parity allocations, or configuring exchange API connectors. Do not use for live leverage trading without extensive dry-run verification. Triggers on: crypto ai trading bot, crypto trading bot, ccxt bot, algorithmic crypto, Agenord.
- **Environment Prerequisites**: Python 3.10+, CCXT, real-time market data APIs. Preflight runs offline in Python 3.10+.
- **Verified Operator Boundaries**: Gate all write and network mutating commands with user review.

## Boundaries & Cross-Routing

- Gate full build export commands and remote asset publishing with user confirmation.
- Respect credential isolation: keep API keys in environment variables or vaults.
