# Upstream Provenance: `51bodila/Gemini-TradingAgents`

- **Repository**: <https://github.com/51bodila/Gemini-TradingAgents>
- **Pinned Commit**: `63e28ef906c538c1cabde4e9fad2c2c5f6c0b3bf` (`2026-11-26`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/51bodila/Gemini-TradingAgents`
- Check out pinned revision: `git checkout 63e28ef906c538c1cabde4e9fad2c2c5f6c0b3bf`
- Required tools: python3, uv

## Key Architecture & Concepts

- **Core Capability**: Operate 51bodila/Gemini-TradingAgents, a multi-agent financial analysis and algorithmic trading framework powered by Google Gemini. Use when orchestrating market sentiment agents, technical analysis workers, risk assessment roles, and automated portfolio rebalancing simulations. Do not use for live brokerage execution without confirmed paper trading (route to crypto-trading or live brokerage API). Triggers on: gemini trading agents, trading agents, market sentiment agent, gemini finance, 51bodila/gemini-tradingagents.
- **Environment Prerequisites**: Python 3.10+, Google Gemini API, yfinance, pandas. Preflight runs offline in Python 3.10+.
- **Verified Operator Boundaries**: Gate all write and network mutating commands with user review.

## Boundaries & Cross-Routing

- Gate full build export commands and remote asset publishing with user confirmation.
- Respect credential isolation: keep API keys in environment variables or vaults.
