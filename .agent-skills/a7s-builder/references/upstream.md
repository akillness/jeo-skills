# A7s Builder Upstream Reference

- **Repository**: <https://github.com/A7s-AI/a7s-builder>
- **Pinned Commit**: `35e354484a56a40449ac77e0d902612c166fc097` (`2026-12-19`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Repository: `git clone --depth 1 --branch main https://github.com/A7s-AI/a7s-builder.git a7s-builder`
- Plan & scaffold: `pnpm create:starter --target ../my-product --preset launch-assistant --plan`, then re-run without `--plan`
- Docker-free local preview: `cd ../my-product && pnpm install --frozen-lockfile && pnpm dev` (requires Node.js `>=24.0.0`, `pnpm 10.34.5`)

## Key Architecture & Concepts

- **Cloudflare-Native Triad**: Standardized on Workers (with Static Assets) + D1 + private R2 + Queues + Containers managed exclusively with Cloudflare `cf` CLI and `cloudflare.config.ts` (zero `wrangler`).
- **Two-Layer Modularity**: 10 physical modules via `--modules`/`--brief`/`--add` (`launch-assistant`, `image`, `video`, `tts`, `agent-api`, `media`, `sandbox`, `marketing`, `a7s`, `commerce`) plus config-switched auth/teams/payments.
- **Billing & Agent Surfaces**: Waffo Pancake, Dodo Payments, and Stripe across subscriptions/credit packs/one-time unlocks; external `POST /api/v1/media/tasks`, `POST /mcp`, `GET /agent.md`, and RBAC bilingual `/admin/*` with `/api/owner/agent/mcp`.
- **Boundaries**: Route Vercel deployments to `vercel-deploy`, Firebase/Genkit stacks to `firebase-cli` or `genkit`, and standalone static landing pages to `landing-page`.
