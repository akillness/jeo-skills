---
name: gemini-trading-agents
description: >
  Operate 51bodila/Gemini-TradingAgents, a multi-agent financial analysis and algorithmic trading framework powered by Google Gemini. Use when orchestrating market sentiment agents, technical analysis workers, risk assessment roles, and automated portfolio rebalancing simulations. Do not use for live brokerage execution without confirmed paper trading (route to crypto-trading or live brokerage API). Triggers on: gemini trading agents, trading agents, market sentiment agent, gemini finance, 51bodila/gemini-tradingagents.
allowed-tools: Read Glob Grep Bash
compatibility: Python 3.10+, Google Gemini API, yfinance, pandas. Preflight runs offline in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/51bodila/Gemini-TradingAgents
  upstream_commit: 63e28ef906c538c1cabde4e9fad2c2c5f6c0b3bf
  pinned_at: "2026-11-26"
---
# Gemini-TradingAgents (`51bodila/Gemini-TradingAgents`)

Source-pinned operator guide for `51bodila/Gemini-TradingAgents` (MIT), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate 51bodila/Gemini-TradingAgents, a multi-agent financial analysis and algorithmic trading framework powered by Google Gemini. Use when orchestrating market sentiment agents, technical analysis workers, risk assessment roles, and automated portfolio rebalancing simulations. Do not use for live brokerage execution without confirmed paper trading (route to crypto-trading or live brokerage API). Triggers on: gemini trading agents, trading agents, market sentiment agent, gemini finance, 51bodila/gemini-tradingagents.
- Triggers on: gemini, trading-agents, financial-analysis, market-signals, multi-agent-trading.
- Route out where appropriate to specialized ecosystem tools.

## Instructions

1. **Run offline preflight first** to confirm tool availability and pinned file integrity:
   ```bash
   python3 scripts/preflight.py --json
   ```

2. **Verify installation channels & environment prerequisites**:
   - Official repository: `git clone https://github.com/51bodila/Gemini-TradingAgents`
   - Upstream commit pin: `63e28ef906c538c1cabde4e9fad2c2c5f6c0b3bf` (2026-11-26)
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
