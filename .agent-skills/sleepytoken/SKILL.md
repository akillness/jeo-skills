---
name: sleepytoken
description: >
  Operate erkamyaman/sleepytoken, a Rust CLI that mines unfinished ideas from local Claude, Codex, Gemini, and other coding-agent sessions, Markdown/Obsidian notes, TODO comments, GitHub issues, and optional Notion/Linear/Jira feeds, grills each into a SPEC.md, and runs installed coding agents overnight until quota limits reset. Use when checking remaining agent budgets (sleepytoken status), ranking mined ideas (sleepytoken ideas), queuing tasks (sleepytoken pin), running overnight builds (sleepytoken run --until HH:MM), or reviewing morning reports (sleepytoken report / replay). Do not use for interactive single-repo TDD loops (route to ralph or nightrun). Triggers on: sleepytoken, leftover ai tokens, overnight coding agents, token reset runner, sleepytoken run.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream ships native binaries (Homebrew, npm, Cargo 1.97+) and drives installed headless agent CLIs.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/erkamyaman/sleepytoken
  upstream_commit: 463727717270cefed666bf1b0ca329c565f80bf7
  pinned_at: "2026-12-10"
---
# Sleepytoken (`erkamyaman/sleepytoken`)

Source-pinned operator guide for `erkamyaman/sleepytoken` (MIT), providing verified workflows for overnight agent orchestration, quota-aware handoffs, and offline manifest preflight checks.

## When to use this skill

- Operate erkamyaman/sleepytoken, a Rust CLI that mines unfinished ideas from local Claude, Codex, Gemini, and other coding-agent sessions, Markdown/Obsidian notes, TODO comments, GitHub issues, and optional Notion/Linear/Jira feeds, grills each into a SPEC.md, and runs installed coding agents overnight until quota limits reset. Use when checking remaining agent budgets (sleepytoken status), ranking mined ideas (sleepytoken ideas), queuing tasks (sleepytoken pin), running overnight builds (sleepytoken run --until HH:MM), or reviewing morning reports (sleepytoken report / replay). Do not use for interactive single-repo TDD loops (route to ralph or nightrun). Triggers on: sleepytoken, leftover ai tokens, overnight coding agents, token reset runner, sleepytoken run.
- Boundary: Confirm paid overage billing is disabled on all agent subscriptions before unattended runs; inspect `sleepytoken ideas` and `sources.markdown` first; gate package installs, overnight `sleepytoken run` launches, and optional external API tokens (`NOTION_TOKEN`, `LINEAR_API_KEY`, `JIRA_*`) with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Verify installation channel and Rust/Node/Homebrew availability before installing:**
   - Homebrew: `brew install erkamyaman/tap/sleepytoken`
   - npm or Cargo (Rust 1.97+): `npm install -g sleepytoken` or `cargo install sleepytoken`
3. **Inspect local agent availability and remaining quota windows before queuing work: `sleepytoken status`**
4. **Preview mined and ranked task candidates from local sessions, Markdown/Obsidian notes, TODOs, and `gh` issues: `sleepytoken ideas`**
5. **Queue a specific task (`sleepytoken pin "prompt"`) or run a scoped overnight window (`sleepytoken run --until 07:30`) while ensuring `git push`/`gh` publishing stay blocked during unattended execution**
6. **Review morning outputs under `~/sleepytoken/<date>/REPORT.md` using `sleepytoken report` and `sleepytoken replay`**
7. **Gate binary installations, external tracker credentials, and unattended `sleepytoken run` execution with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
