---
name: awesome-free-ai-apis
description: >
  Navigate RitOnchain/awesome-free-ai-apis (MIT code + CC-BY-4.0 data), a curated directory and verification toolkit covering 89 verified free AI API providers, 458 free models, zero-card tiers, rate limits, and Claude Code / OpenAI-compatible setup guides. Use when selecting zero-cost LLM API providers, comparing free-tier quotas/no-card requirements, or checking verified `providers/`, `models/`, `guides/`, and `data/` entries. Do not use for running a local gateway proxy (route to freellm-router or amrouter) or local offline Ollama inference (route to all-uncensored-ai). Triggers on: awesome-free-ai-apis, free llm api, free ai providers, no credit card llm api, 458 free models.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream combines MIT scripts/examples with CC-BY-4.0 markdown/data directories of free LLM providers and OpenAI-compatible setups.
license: MIT AND CC-BY-4.0
metadata:
  version: "1.0.0"
  source: https://github.com/RitOnchain/awesome-free-ai-apis
  upstream_commit: be44c5d654178be46d5e28854ef7d224fa5e30d1
  pinned_at: "2026-12-11"
---
# Awesome Free AI APIs (`RitOnchain/awesome-free-ai-apis`)

Source-pinned operator guide for `RitOnchain/awesome-free-ai-apis` (`MIT AND CC-BY-4.0`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Navigate RitOnchain/awesome-free-ai-apis (MIT code + CC-BY-4.0 data), a curated directory and verification toolkit covering 89 verified free AI API providers, 458 free models, zero-card tiers, rate limits, and Claude Code / OpenAI-compatible setup guides. Use when selecting zero-cost LLM API providers, comparing free-tier quotas/no-card requirements, or checking verified `providers/`, `models/`, `guides/`, and `data/` entries. Do not use for running a local gateway proxy (route to freellm-router or amrouter) or local offline Ollama inference (route to all-uncensored-ai). Triggers on: awesome-free-ai-apis, free llm api, free ai providers, no credit card llm api, 458 free models.
- **License & Secret Hygiene**: Dual-licensed (`MIT` code / `CC-BY-4.0` docs & data); never echo or commit API keys, and gate provider signups, live API probes, and host config edits (`CLAUDE.md` / settings) with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Inspect `providers/`, `providers/no-card.md`, `models/`, `data/`, and `guides/` to filter verified providers by card requirement, context window, and rate limit**
3. **Verify recent quota status in `changelog/` and read `DISCLAIMER.md` + `LICENSE` (MIT code + CC-BY-4.0 content attribution)**
4. **Route runtime multi-provider failover/proxy routing to `freellm-router` or `amrouter`, and local offline models to `all-uncensored-ai`**
5. **Keep API keys strictly in environment variables or untracked local secret stores; never print plaintext keys**
6. **Gate account registrations, live endpoint probe scripts in `scripts/`, and Claude Code/client base-URL edits with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
