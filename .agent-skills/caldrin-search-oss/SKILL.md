---
name: caldrin-search-oss
description: >
  Operate ankurmans/caldrin-search-oss, a self-hosted SEO and AI-visibility platform that tracks Google rankings and what AI answers say about a brand on your own Cloudflare account with your own API keys. Use when self-hosting rank tracking, AI-answer visibility monitoring, or the bundled MCP server for search/visibility data on Cloudflare Workers. Do not use for managed paid SEO services or generic product analytics (route to business/marketing). Triggers on: caldrin, caldrin-search, seo visibility, ai visibility, cloudflare seo, ankurmans.
allowed-tools: Read Glob Grep Bash
compatibility: Node.js / npm, Cloudflare Workers and Wrangler. Preflight runs offline in Python 3.10+.
license: AGPL-3.0
metadata:
  version: "1.0.0"
  source: https://github.com/ankurmans/caldrin-search-oss
  upstream_commit: 05bb468546f585cc474ac2a84afa5b55f5b3b389
  pinned_at: "2026-11-30"
---
# Caldrin Search Oss (`ankurmans/caldrin-search-oss`)

Source-pinned operator guide for `ankurmans/caldrin-search-oss` (license `AGPL-3.0`), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate ankurmans/caldrin-search-oss, a self-hosted SEO and AI-visibility platform that tracks Google rankings and what AI answers say about a brand on your own Cloudflare account with your own API keys. Use when self-hosting rank tracking, AI-answer visibility monitoring, or the bundled MCP server for search/visibility data on Cloudflare Workers. Do not use for managed paid SEO services or generic product analytics (route to business/marketing). Triggers on: caldrin, caldrin-search, seo visibility, ai visibility, cloudflare seo, ankurmans.
- Triggers on: caldrin,seo,ai-visibility,cloudflare,mcp-server,self-hosted.
- Route out where appropriate to specialized ecosystem tools.

## Instructions

1. **Run offline preflight first** to confirm tool availability and pinned file integrity:
   ```bash
   python3 scripts/preflight.py --json
   ```

2. **Verify installation channels & environment prerequisites**:
   - Official repository: `git clone https://github.com/ankurmans/caldrin-search-oss`
   - Upstream commit pin: `05bb468546f585cc474ac2a84afa5b55f5b3b389` (2026-11-30)
   - Upstream license: `AGPL-3.0`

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
