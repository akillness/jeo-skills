# Lowb.cc Upstream Reference

- **Repository**: <https://github.com/xuliang2024/lowb>
- **Pinned Commit**: `d44a9d0486c880316817b8925fae24357897c517` (`2026-12-19`)
- **License**: `NOASSERTION`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Repository (pure frontend, default demo mode): `git clone https://github.com/xuliang2024/lowb.git && cd lowb && npm install && npm run dev` (`http://localhost:5185`)
- CLI (inspect before running): `curl -fsSL https://lowb.cc/cli/install.sh | sh` (optional `--agent claude|codex|opencode|cursor|all` edits host config — ask confirmation first)
- GEO endpoint: `https://lowb.cc/llms.txt` (keyless read-only summary)

## Key Architecture & Concepts

- **Source-Available License Boundary**: `Lowb.cc Source Available License 1.0` (`NOASSERTION`) allows study, local non-commercial runs, internal research, and normal-rate CLI queries; prohibits commercial hosting, ads/affiliates, competitive clones, bulk scraping, and API proxying.
- **Frontend-Only Open Repo**: Ships React 18 + Vite UI, demo data mode (`VITE_DATA_MODE=demo`), `lowb` CLI distribution docs, and public read-only API contract (`VITE_DATA_MODE=api` is opt-in); crawlers/backend remain private.
- **Procurement CLI**: `lowb catalog`, `lowb products search`, `lowb compare` (90-day change-only history), `lowb relays list` (170+ relays, 30-day heartbeats), and `lowb changes`.
- **Boundaries**: Route free official LLM API tiers to `awesome-free-ai-apis`, static 84-relay tier rankings to `ai-api-gateway-rankings`, and local LLM failover routers to `amrouter` or `freellm-router`.
