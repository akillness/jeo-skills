---
name: google-skills
description: >
  Browse, inspect, and selectively adopt google/skills (Apache-2.0), Google's official Agent Skills catalog for Google products and Google Cloud (IAM/onboarding/foundation recipes, multi-product solution architectures, Agent Gateway security, agentic analytics, and plugins indexed in `index.json`). Use when finding or selectively installing official Google / Google Cloud agent skills via `npx skills add google/skills` or auditing `index.json`. Do not use for Anthropic's official skill catalog (route to official-agent-skills) or day-to-day Google Workspace Docs/Gmail/Drive automation (route to google-workspace). Triggers on: google/skills, google agent skills, google cloud skills, npx skills add google/skills, google skills catalog.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream is an official Apache-2.0 Agent Skills catalog (`index.json`, `skills/`, `plugins/`, `.claude-plugin/`) installable selectively via `npx skills add google/skills`.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/google/skills
  upstream_commit: b1bd1fc39225d75993056b6e973509bb7d8327d6
  pinned_at: "2026-12-17"
---
# Google Agent Skills (`google/skills`)

Source-pinned operator guide for `google/skills` (`Apache-2.0`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Browse, inspect, and selectively adopt google/skills (Apache-2.0), Google's official Agent Skills catalog for Google products and Google Cloud (IAM/onboarding/foundation recipes, multi-product solution architectures, Agent Gateway security, agentic analytics, and plugins indexed in `index.json`). Use when finding or selectively installing official Google / Google Cloud agent skills via `npx skills add google/skills` or auditing `index.json`. Do not use for Anthropic's official skill catalog (route to official-agent-skills) or day-to-day Google Workspace Docs/Gmail/Drive automation (route to google-workspace). Triggers on: google/skills, google agent skills, google cloud skills, npx skills add google/skills, google skills catalog.
- **License & Boundary**: `Apache-2.0`; keep zero upstream `skills/` trees or `index.json` catalog blobs vendored in `jeo-skills`. Prefer inspecting `index.json` and installing only the needed subset of skills rather than dumping the entire catalog into a global skills root; gate `npx skills add google/skills`, `npx skills update`, and any GCP/IAM mutations with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Query the upstream `index.json` (or `README.md` catalog sections) to identify only the specific Google / Google Cloud skills relevant to the task instead of bulk-installing the entire repository**
3. **Distinguish Google Cloud architecture/IAM/solution skills (`google/skills`) from Anthropic's catalog (`official-agent-skills`) and Google Workspace Docs/Gmail/Drive operations (`google-workspace`)**
4. **Prefer project-scoped installation or selective `--skill` flags when invoking `npx skills add google/skills` so unrelated Google Cloud skills do not bloat the agent's context window**
5. **Keep `gcloud` authentication, IAM role grants, and billing-enabled GCP resource deployments gated behind explicit user review**
6. **Gate `git clone`, `npx skills add google/skills`, `npx skills update`, and any cloud infrastructure changes with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
