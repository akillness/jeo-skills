---
name: token-optimizer
description: >
  Operate alexgreensh/token-optimizer, an advanced context diagnostic and token optimizer for long-running Claude coding sessions. Use when debugging ghost tokens, preventing context compaction quality decay, profiling conversation turn bloat, and recovering lost prompt cache stability. Do not use for raw terminal pipe compression (route to claude-squeeze). Triggers on: token-optimizer, ghost tokens, context compaction, claude token waste, context quality decay, prompt cache optimization.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Operates alongside Claude Code, Codex, and modern AI coding agent harnesses.
license: NOASSERTION
metadata:
  version: "1.0.0"
  source: https://github.com/alexgreensh/token-optimizer
  upstream_commit: 622ad74584d21e407f6c5b5c67caabb4e988e46a
  pinned_at: "2026-12-01"
---
# Token Optimizer (`alexgreensh/token-optimizer`)

Source-pinned operator guide for `alexgreensh/token-optimizer` (NOASSERTION), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate alexgreensh/token-optimizer, an advanced context diagnostic and token optimizer for long-running Claude coding sessions. Use when debugging ghost tokens, preventing context compaction quality decay, profiling conversation turn bloat, and recovering lost prompt cache stability. Do not use for raw terminal pipe compression (route to claude-squeeze). Triggers on: token-optimizer, ghost tokens, context compaction, claude token waste, context quality decay, prompt cache optimization.
- Triggers on: token-optimizer, context-compaction, ghost-tokens, prompt-caching, claude-code, token-diagnostics, context-quality.
- Boundary: Gate all mutating system commands, network egress, and irreversible file removals with user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Analyze transcript sessions in ~/.claude/projects to quantify ghost token generation and compaction drop-offs**
3. **Identify recurring prompt bloat, repeated tool outputs, and cache-breaking modifications**
4. **Apply targeted compaction rules and structured memory handoffs to preserve reasoning quality**
5. **Gate aggressive context truncation to ensure critical architectural decisions are not lost**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
