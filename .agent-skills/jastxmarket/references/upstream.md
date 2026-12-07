# Upstream Provenance: `nazribenla/jastxmarket`

- **Repository**: <https://github.com/nazribenla/jastxmarket>
- **Pinned Commit**: `222f27360f2c827b76d6105acbc6caae6f07b4d4` (`2026-12-05`)
- **License**: `MIT`
- **Primary Interface**: `service`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/nazribenla/jastxmarket.git`
- Toolchain check & local install: `node scripts/check-env.mjs` then `make install` (`uv venv --python 3.11` backend + `npm install` frontend)
- Container stack: `docker compose up --build -d` (FastAPI on `:8000`, Next.js on `:3000`)
- Supported runtimes/tools: python3, uv, node, docker

## Key Architecture & Concepts

- **NautilusTrader + ArcticDB Engine**: Event-driven Rust-backed backtesting with zero look-ahead bias and Man Group ArcticDB versioned time-series storage (`scripts/seed-arcticdb.py`).
- **Pine Lab & 4-Agent AI Quant Desk**: Transpiles TradingView Pine Script v4/v5/v6 to Nautilus Python strategies alongside Macro VIX, Tech RSI-2, GS-style Risk Matrix, and Architect agents.
- **Capital Vault & IBKR Runner**: Includes daily loss breakers, VaR/CVaR/Sortino/Calmar metrics, and `python -m jastx.live.ibkr_runner --symbol AAPL --strategy rsi2_connors --dry-run`.
- **Strict Paper/Dry-Run Boundary**: Never enable live order routing or real broker accounts without explicit human sign-off and independent audit.
- **Safe Operation**: Verified offline preflight validation (`scripts/preflight.py --json`) with SHA-256 file integrity digests; no upstream code is vendored.
- **Boundaries**: Paper-trading and `--dry-run` backtesting ONLY by default. Strictly gate live Interactive Brokers execution, broker credentials, Finnhub API keys, and Docker service launches with explicit user confirmation. Not financial advice.
