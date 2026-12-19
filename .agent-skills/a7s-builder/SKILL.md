---
name: a7s-builder
description: >
  Operate A7s-AI/a7s-builder (MIT), an agent-native full-stack AI SaaS starter built on Cloudflare Workers, D1, R2, Queues, Containers, and TanStack Start using Cloudflare's cf CLI (zero wrangler), featuring two-layer modularity (pnpm create:starter --plan, incremental --add modules), 3 payment gateways (Waffo Pancake, Dodo Payments, Stripe), bilingual /admin/* with Admin MCP (/api/owner/agent/mcp), external agent REST/MCP surfaces (/api/v1/media/tasks, POST /mcp, GET /agent.md), bundle budget checks (pnpm run budget:check), and A7s Analytics (pnpm growth). Use when planning or scaffolding a Cloudflare-native paid AI product with a7s-builder or running a Docker-free $0 local preview. Do not use for Vercel deployments (route to vercel-deploy), Firebase/Genkit stacks (route to firebase-cli or genkit), or standalone static marketing pages (route to landing-page). Triggers on: a7s-builder, a7s builder, wish-driven coding cloudflare, cloudflare workers d1 r2 saas starter, pnpm create:starter.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream requires Node.js >=24.0.0, pnpm 10.34.5, and Cloudflare cf CLI (not wrangler) for live deployment.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/A7s-AI/a7s-builder
  upstream_commit: 35e354484a56a40449ac77e0d902612c166fc097
  pinned_at: "2026-12-19"
---
# A7s Builder (`A7s-AI/a7s-builder`)

Source-pinned operator guide for `A7s-AI/a7s-builder` (`MIT`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate A7s-AI/a7s-builder (MIT), an agent-native full-stack AI SaaS starter built on Cloudflare Workers, D1, R2, Queues, Containers, and TanStack Start using Cloudflare's cf CLI (zero wrangler), featuring two-layer modularity (pnpm create:starter --plan, incremental --add modules), 3 payment gateways (Waffo Pancake, Dodo Payments, Stripe), bilingual /admin/* with Admin MCP (/api/owner/agent/mcp), external agent REST/MCP surfaces (/api/v1/media/tasks, POST /mcp, GET /agent.md), bundle budget checks (pnpm run budget:check), and A7s Analytics (pnpm growth). Use when planning or scaffolding a Cloudflare-native paid AI product with a7s-builder or running a Docker-free $0 local preview. Do not use for Vercel deployments (route to vercel-deploy), Firebase/Genkit stacks (route to firebase-cli or genkit), or standalone static marketing pages (route to landing-page). Triggers on: a7s-builder, a7s builder, wish-driven coding cloudflare, cloudflare workers d1 r2 saas starter, pnpm create:starter.
- **License & Boundary**: `MIT`; keep reserved brand marks, founder-authorized portraits, QR codes (`THIRD_PARTY_NOTICES.md`), and sponsor affiliate links unvendored and opt-in. Start with `--plan` and `$0` local preview (`pnpm dev`), scope `a7s_adm_*` Admin MCP keys tightly, and gate repo clones, `cf` deployments, payment webhook secrets, and `pnpm growth draft` PRs with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Confirm `node` (`>=24.0.0`), `pnpm` (`10.34.5`), and pinned Cloudflare `cf` CLI availability (never substitute `wrangler` for `cloudflare.config.ts` workflows)**
3. **Plan before scaffolding: run `pnpm create:starter --target ../my-product --preset launch-assistant --plan`, scaffold, install with `--frozen-lockfile`, and preview locally at `$0` via `pnpm dev`**
4. **Keep reserved brand assets/portraits/QR codes (`THIRD_PARTY_NOTICES.md`) unvendored and treat sponsor links (BF16.ai, EvoLink, Waffo Pancake, Dodo Payments) as strictly opt-in**
5. **Run `pnpm run budget:check`, scope `/account/apikeys` and revocable `a7s_adm_*` Admin MCP keys tightly, and verify D1 migrations `0001..0011` and webhook signatures before production launch**
6. **Gate repo clones, paid Cloudflare Workers/D1/R2/Containers provisioning, `cf` deploys, payment/email secrets, and `pnpm growth draft` GitHub Draft PRs with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
