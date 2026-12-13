---
name: awesome-chatgpt-trading
description: >
  Operate 51bodila/awesome-chatgpt-trading (MIT code AND CC-BY-4.0 content), a two-path quant trading curriculum and AI trading agent team workflow (Vibe-Trading, TradingAgents, OpenAI Agents SDK, bull vs bear committee, 44 strategies, 13 backtests, paper/Alpaca adapters). Use when exploring quant lessons, reviewing strategy/backtest scripts, or testing paper-trading agent setups. Do not use for Gemini-driven multi-agent trading (route to gemini-trading-agents), crypto signal bots (route to crypto-ai-trading-bot), or pure quant backtest pipelines (route to jastxmarket). Triggers on: awesome-chatgpt-trading, chatgpt trading, vibe-trading, bull vs bear trading agents, alpaca agents sdk.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream combines MIT code (code/, desk/, scripts/, .agents/, .codex/) with CC-BY-4.0 quant curriculum and backtesting guides.
license: MIT AND CC-BY-4.0
metadata:
  version: "1.0.0"
  source: https://github.com/51bodila/awesome-chatgpt-trading
  upstream_commit: 7e7beaeffc283f8b3f93e5bc888138cc217ea233
  pinned_at: "2026-12-13"
---
# Awesome ChatGPT Trading (`51bodila/awesome-chatgpt-trading`)

Source-pinned operator guide for `51bodila/awesome-chatgpt-trading` (`MIT AND CC-BY-4.0`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate 51bodila/awesome-chatgpt-trading (MIT code AND CC-BY-4.0 content), a two-path quant trading curriculum and AI trading agent team workflow (Vibe-Trading, TradingAgents, OpenAI Agents SDK, bull vs bear committee, 44 strategies, 13 backtests, paper/Alpaca adapters). Use when exploring quant lessons, reviewing strategy/backtest scripts, or testing paper-trading agent setups. Do not use for Gemini-driven multi-agent trading (route to gemini-trading-agents), crypto signal bots (route to crypto-ai-trading-bot), or pure quant backtest pipelines (route to jastxmarket). Triggers on: awesome-chatgpt-trading, chatgpt trading, vibe-trading, bull vs bear trading agents, alpaca agents sdk.
- **Boundary**: Enforce `DISCLAIMER.md` educational/paper-trading scope, keep MIT/CC-BY-4.0 separation unvendored, never print brokerage credentials, and gate dependency installs or live Alpaca orders with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Read `DISCLAIMER.md`, `LICENSE` (MIT code / CC-BY-4.0 docs), and `AGENTS.md` before running strategy or desk workflows**
3. **Inspect `foundations/`, `learn/`, `strategies/`, `backtesting/`, and `risk/` offline before configuring brokerage adapters**
4. **Default strictly to offline backtesting (`backtesting/`) or paper-trading simulation with explicit risk controls (`risk/`)**
5. **Keep OpenAI/Alpaca/on-chain API keys in untracked environment variables; never echo credentials in logs or prompts**
6. **Gate `pip install`, data downloads, `.codex`/`.agents` syncs, and any live capital/Alpaca trade execution with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
