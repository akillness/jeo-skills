---
name: ai-api-gateway-rankings
description: >
  Navigate lmdk321321/AI-API-Gateway-Rankings, a reference index comparing 84 AI API gateways and relays worldwide across 6 value tiers with USD/1M token pricing tables, METHODOLOGY.md, data/, and index.html. Use when comparing commercial/relay AI API gateway pricing or checking relay tier rankings and methodology. Do not use for verified free official LLM API tiers (route to awesome-free-ai-apis), running a local failover proxy (route to amrouter or freellm-router), or offline local inference (route to all-uncensored-ai or strata). Note NOASSERTION license (zero upstream data vendored). Triggers on: ai-api-gateway-rankings, api relay ranking, api gateway pricing, llm relay tiers.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream publishes static HTML/Markdown/JSON gateway rankings (84 relays across 6 tiers) with METHODOLOGY.md.
license: NOASSERTION
metadata:
  version: "1.0.0"
  source: https://github.com/lmdk321321/AI-API-Gateway-Rankings
  upstream_commit: 717b8ac07755a51dad290ba0da94e99db5f73aa2
  pinned_at: "2026-12-13"
---
# AI API Gateway Rankings (`lmdk321321/AI-API-Gateway-Rankings`)

Source-pinned operator guide for `lmdk321321/AI-API-Gateway-Rankings` (`NOASSERTION`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Navigate lmdk321321/AI-API-Gateway-Rankings, a reference index comparing 84 AI API gateways and relays worldwide across 6 value tiers with USD/1M token pricing tables, METHODOLOGY.md, data/, and index.html. Use when comparing commercial/relay AI API gateway pricing or checking relay tier rankings and methodology. Do not use for verified free official LLM API tiers (route to awesome-free-ai-apis), running a local failover proxy (route to amrouter or freellm-router), or offline local inference (route to all-uncensored-ai or strata). Note NOASSERTION license (zero upstream data vendored). Triggers on: ai-api-gateway-rankings, api relay ranking, api gateway pricing, llm relay tiers.
- **License & Trust Boundary**: Upstream has no SPDX LICENSE (`NOASSERTION`); keep zero upstream data vendored, warn against sending proprietary code/secrets through unvetted third-party relays, and gate signups or base-URL config changes with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Inspect `METHODOLOGY.md`, `README.md`, and `data/` offline to understand how the 6 tiers and USD/1M token rates are scored**
3. **Cross-check security, privacy, and ToS risks before trusting any third-party relay with sensitive prompts, code, or API keys**
4. **Route zero-cost official provider lookups to `awesome-free-ai-apis` and self-hosted gateway routing to `amrouter` or `freellm-router`**
5. **Verify current live pricing on the provider's official endpoint since static Markdown/HTML rankings lag price updates**
6. **Gate external relay signups, billing actions, and host base-URL edits (`OPENAI_BASE_URL` / `ANTHROPIC_BASE_URL`) with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
