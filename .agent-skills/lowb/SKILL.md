---
name: lowb
description: >
  Operate xuliang2024/lowb (Lowb.cc Source Available License 1.0, NOASSERTION — non-commercial/personal & internal research only), the React/Vite portal and zero-dependency AI Agent procurement CLI (lowb catalog, lowb products search, lowb compare, lowb relays list, lowb changes, llms.txt) comparing 1,440+ shops, 39,500+ AI subscription SKUs with 90-day change-only price history, and 170+ API relay 30-day uptime heartbeats. Use when running personal/internal market research via the lowb CLI or demo-mode frontend (VITE_DATA_MODE=demo). Do not use for verified free official LLM API tiers (route to awesome-free-ai-apis), static 84-relay global tier methodology rankings (route to ai-api-gateway-rankings), or running a local LLM failover router (route to amrouter or freellm-router). Triggers on: lowb, lowb.cc, ai subscription price comparison cli, api relay heartbeat monitor, lowb compare.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream CLI runs on Node.js >=18 or Bun; frontend runs on React 18 + Vite (default demo mode on localhost:5185).
license: NOASSERTION
metadata:
  version: "1.0.0"
  source: https://github.com/xuliang2024/lowb
  upstream_commit: d44a9d0486c880316817b8925fae24357897c517
  pinned_at: "2026-12-19"
---
# Lowb.cc (`xuliang2024/lowb`)

Source-pinned operator guide for `xuliang2024/lowb` (`NOASSERTION`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate xuliang2024/lowb (Lowb.cc Source Available License 1.0, NOASSERTION — non-commercial/personal & internal research only), the React/Vite portal and zero-dependency AI Agent procurement CLI (lowb catalog, lowb products search, lowb compare, lowb relays list, lowb changes, llms.txt) comparing 1,440+ shops, 39,500+ AI subscription SKUs with 90-day change-only price history, and 170+ API relay 30-day uptime heartbeats. Use when running personal/internal market research via the lowb CLI or demo-mode frontend (VITE_DATA_MODE=demo). Do not use for verified free official LLM API tiers (route to awesome-free-ai-apis), static 84-relay global tier methodology rankings (route to ai-api-gateway-rankings), or running a local LLM failover router (route to amrouter or freellm-router). Triggers on: lowb, lowb.cc, ai subscription price comparison cli, api relay heartbeat monitor, lowb compare.
- **License & Boundary**: `Lowb.cc Source Available License 1.0` (`NOASSERTION`) + `DATA_LICENSE.md` + `TRADEMARKS.md`: zero upstream source code, production data exports, or brand assets vendored in `jeo-skills`. Permitted strictly for personal/internal non-commercial research and normal-rate `lowb` CLI queries — refuse commercial hosting, competitive mirrors, bulk scraping, or proxying `https://lowb.cc/api/v1/public/*`. Lowb.cc neither sells accounts nor guarantees merchants; gate `curl ... | sh` installs, `--agent` config edits, and `npm install` with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Enforce `Lowb.cc Source Available License 1.0`, `DATA_LICENSE.md`, and `TRADEMARKS.md`: limit use to personal/internal non-commercial research and normal-rate public queries; refuse commercial hosting, competitive mirrors, bulk scraping, or API proxying**
3. **Check `node` (`>=18`) or `bun` and whether `lowb` is already installed; inspect the installer script and gate `curl -fsSL https://lowb.cc/cli/install.sh | sh` and `--agent` host config writes with explicit user confirmation**
4. **Use read-only `lowb` procurement commands (`lowb catalog`, `lowb products search --warranty --stock in_stock`, `lowb compare`, `lowb relays list --online-only`, `lowb changes`) or `https://lowb.cc/llms.txt`**
5. **Warn users that Lowb.cc does not sell accounts or guarantee merchants: highlight gray-market/shared-account ToS risks and never route private API keys or sensitive prompts through unvetted third-party relays**
6. **Default local frontend exploration to `VITE_DATA_MODE=demo` (`http://localhost:5185`) and gate `npm install` or switching `VITE_DATA_MODE=api` with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
