---
name: how-agentic
description: >
  Navigate and apply datawhalechina/how-agentic (《从零开始设计智能体》 / Designing an AI Agent from Scratch), Datawhale's bilingual open-source learning handbook and companion Python experiments covering agent foundations, tool execution, context engineering, knowledge and memory architectures, and multi-agent collaboration. Use when studying or teaching 2026 agent design principles, following chapter-by-chapter Python implementations, or building local docs from `site.json`. Do not use as a production runtime SDK (route to langgraph-fundamentals or deep-agents-core). Triggers on: how-agentic, datawhale how-agentic, 从零开始设计智能体, designing an ai agent from scratch, datawhale agent handbook.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Companion learning handbook and Python code experiments (`datawhalechina/how-agentic`).
license: NOASSERTION
metadata:
  version: "1.0.0"
  source: https://github.com/datawhalechina/how-agentic
  upstream_commit: 22d3680cde11e9d17d7d85e227eba915f2798b6b
  pinned_at: "2026-12-06"
---
# How-Agentic (`datawhalechina/how-agentic`)

Source-pinned operator guide for `datawhalechina/how-agentic` (NOASSERTION), providing verified setup workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Navigate and apply datawhalechina/how-agentic (《从零开始设计智能体》 / Designing an AI Agent from Scratch), Datawhale's bilingual open-source learning handbook and companion Python experiments covering agent foundations, tool execution, context engineering, knowledge and memory architectures, and multi-agent collaboration. Use when studying or teaching 2026 agent design principles, following chapter-by-chapter Python implementations, or building local docs from `site.json`. Do not use as a production runtime SDK (route to langgraph-fundamentals or deep-agents-core). Triggers on: how-agentic, datawhale how-agentic, 从零开始设计智能体, designing an ai agent from scratch, datawhale agent handbook.
- Boundary: Upstream repository has no LICENSE file at the pinned commit (`NOASSERTION`); treat textbook prose and code as reference/study material and gate cloning, local docs builds, or LLM API calls with user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Select target learning path (Chinese or English) from `site.json` (`part01` fundamentals vs `part02` applied memory and multi-agent practice)**
3. **Clone `datawhalechina/how-agentic` locally only when running companion experiments under `code/` or local docs tooling under `tools/`**
4. **Create an isolated Python virtual environment before installing chapter dependencies or calling external LLM APIs**
5. **Map handbook concepts (tool execution, context organization, memory, multi-agent coordination) into small runnable experiments**
6. **Respect `NOASSERTION` license status and gate any network installs or API key usage with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
