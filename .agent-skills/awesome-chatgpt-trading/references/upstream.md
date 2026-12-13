# Upstream Provenance: `51bodila/awesome-chatgpt-trading`

- **Repository**: <https://github.com/51bodila/awesome-chatgpt-trading>
- **Pinned Commit**: `7e7beaeffc283f8b3f93e5bc888138cc217ea233` (`2026-12-13`)
- **License**: `MIT AND CC-BY-4.0`
- **Primary Interface**: `workflow`

## Installation & Setup Channels

- Repository: `git clone https://github.com/51bodila/awesome-chatgpt-trading.git`
- Learning & strategy directories: `foundations/`, `learn/`, `learning-map/`, `strategies/`, `backtesting/`, `risk/`
- Agent & execution folders: `code/`, `desk/`, `.agents/`, `.codex/`, `scripts/` (`MIT`), docs (`CC-BY-4.0`)

## Key Architecture & Concepts

- **Two-Path Quant Curriculum + Agent Desk**: Combines zero-to-quant lessons (`learn/`, `interview-prep/`) with a multi-agent bull/bear committee and strategy/backtest tooling.
- **Dual License (`MIT` + `CC-BY-4.0`)**: Code under `code/`, `desk/`, `scripts/`, `.agents/`, `.codex/` is MIT; written guides carry CC-BY-4.0 attribution.
- **Paper-First Safety**: Requires reading `DISCLAIMER.md` and testing strategies in offline backtests or paper accounts before any live order wiring.
- **Boundaries**: Route Google Gemini trading workflows to `gemini-trading-agents`, crypto trading to `crypto-ai-trading-bot`, and standalone backtests to `jastxmarket`.
