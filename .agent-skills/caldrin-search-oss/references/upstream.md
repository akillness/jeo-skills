# Upstream Provenance: `ankurmans/caldrin-search-oss`

- **Repository**: <https://github.com/ankurmans/caldrin-search-oss>
- **Pinned Commit**: `05bb468546f585cc474ac2a84afa5b55f5b3b389` (`2026-11-30`)
- **License**: `AGPL-3.0`
- **Primary Interface**: `service`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/ankurmans/caldrin-search-oss`
- Check out pinned revision: `git checkout 05bb468546f585cc474ac2a84afa5b55f5b3b389`
- Required tools: node, npm, wrangler

## Key Architecture & Concepts

- **Core Capability**: Operate ankurmans/caldrin-search-oss, a self-hosted SEO and AI-visibility platform that tracks Google rankings and what AI answers say about a brand on your own Cloudflare account with your own API keys. Use when self-hosting rank tracking, AI-answer visibility monitoring, or the bundled MCP server for search/visibility data on Cloudflare Workers. Do not use for managed paid SEO services or generic product analytics (route to business/marketing). Triggers on: caldrin, caldrin-search, seo visibility, ai visibility, cloudflare seo, ankurmans.
- **Environment Prerequisites**: Node.js / npm, Cloudflare Workers and Wrangler. Preflight runs offline in Python 3.10+.
- **Verified Operator Boundaries**: Gate all write and network mutating commands with user review.
- **Audit Note**: AGPL-3.0 obligations apply if the service is offered to third parties; no upstream code is vendored here.

## Boundaries & Cross-Routing

- Gate full build export commands and remote asset publishing with user confirmation.
- Respect credential isolation: keep API keys in environment variables or vaults.
