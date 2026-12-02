---
name: claude-code-router
description: >
  Operate musistudio/claude-code-router, an open-source local control plane and intelligent multi-model router for AI coding agents. Use when directing simple code edits, linting, and boilerplate tasks to fast/cheap models (Claude 3.5 Haiku, DeepSeek V3, Ollama) while reserving heavy architectural reasoning for flagship models (Claude 3.5 Sonnet / Opus). Do not use for reverse proxying raw non-AI HTTP traffic. Triggers on: claude-code-router, model router, ai control plane, cheap model routing, multi-model claude, cost-effective coding agent.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Operates alongside Claude Code, Codex, and modern AI coding agent harnesses.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/musistudio/claude-code-router
  upstream_commit: 6b6ca0cbc47398fb95d55cf01cc5734d45da1130
  pinned_at: "2026-11-21"
---
# Claude Code Router (`musistudio/claude-code-router`)

Source-pinned operator guide for `musistudio/claude-code-router` (MIT), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate musistudio/claude-code-router, an open-source local control plane and intelligent multi-model router for AI coding agents. Use when directing simple code edits, linting, and boilerplate tasks to fast/cheap models (Claude 3.5 Haiku, DeepSeek V3, Ollama) while reserving heavy architectural reasoning for flagship models (Claude 3.5 Sonnet / Opus). Do not use for reverse proxying raw non-AI HTTP traffic. Triggers on: claude-code-router, model router, ai control plane, cheap model routing, multi-model claude, cost-effective coding agent.
- Triggers on: claude-code-router, multi-model-router, cost-optimization, ai-control-plane, claude-code, model-fallback, intelligent-routing.
- Boundary: Gate all mutating system commands, network egress, and irreversible file removals with user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Deploy and start the local router: `npx claude-code-router` or configure backend endpoints**
3. **Configure task routing rules: map routine code edits to budget models and complex designs to frontier models**
4. **Monitor per-request token usage, latency, and cost savings across model providers**
5. **Gate routing fallbacks with automated quality validation checks**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
