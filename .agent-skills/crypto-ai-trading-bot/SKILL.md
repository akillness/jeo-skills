---
name: crypto-ai-trading-bot
description: >
  Operate Agenord/crypto-ai-trading-bot, a community-driven cryptocurrency algorithmic trading bot featuring real-time market data analysis, technical indicators, and automated portfolio rebalancing. Use when backtesting trading strategies across historical orderbooks, simulating risk-parity allocations, or configuring exchange API connectors. Do not use for live leverage trading without extensive dry-run verification. Triggers on: crypto ai trading bot, crypto trading bot, ccxt bot, algorithmic crypto, Agenord.
allowed-tools: Read Glob Grep Bash
compatibility: Python 3.10+, CCXT, real-time market data APIs. Preflight runs offline in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/Agenord/crypto-ai-trading-bot
  upstream_commit: 3e62b3274ed997a9aa2c92b96abeaaa4225e2676
  pinned_at: "2026-11-28"
---
# Crypto AI Trading Bot (`Agenord/crypto-ai-trading-bot`)

Source-pinned operator guide for `Agenord/crypto-ai-trading-bot` (MIT), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate Agenord/crypto-ai-trading-bot, a community-driven cryptocurrency algorithmic trading bot featuring real-time market data analysis, technical indicators, and automated portfolio rebalancing. Use when backtesting trading strategies across historical orderbooks, simulating risk-parity allocations, or configuring exchange API connectors. Do not use for live leverage trading without extensive dry-run verification. Triggers on: crypto ai trading bot, crypto trading bot, ccxt bot, algorithmic crypto, Agenord.
- Triggers on: crypto-trading, ai-trading-bot, ccxt, portfolio-management, algorithmic-trading.
- Route out where appropriate to specialized ecosystem tools.

## Instructions

1. **Run offline preflight first** to confirm tool availability and pinned file integrity:
   ```bash
   python3 scripts/preflight.py --json
   ```

2. **Verify installation channels & environment prerequisites**:
   - Official repository: `git clone https://github.com/Agenord/crypto-ai-trading-bot`
   - Upstream commit pin: `3e62b3274ed997a9aa2c92b96abeaaa4225e2676` (2026-11-28)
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
