---
name: jastxmarket
description: >
  Operate nazribenla/jastxmarket, an open-source AI-native quantitative trading workbench combining a FastAPI + NautilusTrader (Rust) + Man Group ArcticDB backend with a Next.js Quant Terminal, TradingView Pine Script v4/v5/v6 transpiler (Pine Lab), 4-agent investment committee, and Interactive Brokers paper/live runner. Use when running local quant backtests, seeding ArcticDB equity data, transpiling Pine strategies, or dry-running IBKR paper configs. Do not use for unattended live capital trading without explicit risk sign-off. Triggers on: jastxmarket, jastx, noki quant, pine lab transpiler, nautilustrader arcticdb, ai quant desk, ibkr_runner.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream uses Python 3.11+ (`uv`), Node.js 20+, NautilusTrader, Man Group ArcticDB, and Docker Compose.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/nazribenla/jastxmarket
  upstream_commit: 222f27360f2c827b76d6105acbc6caae6f07b4d4
  pinned_at: "2026-12-05"
---
# JASTX Market (`nazribenla/jastxmarket`)

Source-pinned operator guide for `nazribenla/jastxmarket` (MIT), providing verified setup workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate nazribenla/jastxmarket, an open-source AI-native quantitative trading workbench combining a FastAPI + NautilusTrader (Rust) + Man Group ArcticDB backend with a Next.js Quant Terminal, TradingView Pine Script v4/v5/v6 transpiler (Pine Lab), 4-agent investment committee, and Interactive Brokers paper/live runner. Use when running local quant backtests, seeding ArcticDB equity data, transpiling Pine strategies, or dry-running IBKR paper configs. Do not use for unattended live capital trading without explicit risk sign-off. Triggers on: jastxmarket, jastx, noki quant, pine lab transpiler, nautilustrader arcticdb, ai quant desk, ibkr_runner.
- Boundary: Paper-trading and `--dry-run` backtesting ONLY by default. Strictly gate live Interactive Brokers execution, broker credentials, Finnhub API keys, and Docker service launches with explicit user confirmation. Not financial advice.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Verify Python 3.11+, `uv`, and Node.js 20+ using `node scripts/check-env.mjs` inside a cloned checkout**
3. **Install backend and frontend dependencies (`make install`) and verify unit/API tests (`cd backend && .venv/bin/pytest -v`)**
4. **Seed local time-series storage with `cd backend && .venv/bin/python ../scripts/seed-arcticdb.py` before running backtests**
5. **Start local services on demand (`make dev-backend`, `make dev-frontend`, or `make docker-up`) with API keys kept strictly in `.env`**
6. **Validate Interactive Brokers integration in dry-run mode only: `.venv/bin/python -m jastx.live.ibkr_runner --symbol AAPL --strategy rsi2_connors --dry-run`**
7. **Block any live-trading execution, real-money order placement, or unapproved secret writes without explicit user authorization**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
