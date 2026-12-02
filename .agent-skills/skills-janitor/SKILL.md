---
name: skills-janitor
description: >
  Operate khendzel/skills-janitor, a zero-dependency context pruner and security audit utility for Claude Code skills, subagents, and MCP servers. Use when auditing installed skills for prompt injection risks, measuring wasted context tokens loaded at session startup, and safely removing unused skills or subagents. Do not use for general file deletion. Triggers on: skills-janitor, skill janitor, clean claude skills, audit mcp servers, prune agent skills, token waste claude code.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Operates alongside Claude Code, Codex, and modern AI coding agent harnesses.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/khendzel/skills-janitor
  upstream_commit: 4b42f391fd537b791d1c09c7825be0bc641fd41c
  pinned_at: "2026-09-30"
---
# Skills Janitor (`khendzel/skills-janitor`)

Source-pinned operator guide for `khendzel/skills-janitor` (MIT), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate khendzel/skills-janitor, a zero-dependency context pruner and security audit utility for Claude Code skills, subagents, and MCP servers. Use when auditing installed skills for prompt injection risks, measuring wasted context tokens loaded at session startup, and safely removing unused skills or subagents. Do not use for general file deletion. Triggers on: skills-janitor, skill janitor, clean claude skills, audit mcp servers, prune agent skills, token waste claude code.
- Triggers on: skills-janitor, claude-code, skill-audit, context-optimization, mcp-cleanup, token-cost, agent-hygiene.
- Boundary: Gate all mutating system commands, network egress, and irreversible file removals with user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Execute `skills-janitor` shell script to inspect currently installed skills in ~/.claude/skills and MCP configs**
3. **Review detected prompt injection heuristics and token consumption metrics per skill**
4. **Selectively prune unused skills or swipe away high-overhead extensions**
5. **Gate permanent skill file deletion with user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
