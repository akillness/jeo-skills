---
name: agent-desktop
description: >
  Operate vercel-labs/agent-desktop (Apache-2.0), Vercel Labs' OS accessibility-tree computer-use CLI and C library for macOS, Windows, and Linux that returns structured JSON UI trees with element refs so AI agents click, type, and verify desktop apps without pixel matching or vision-only guessing. Use when automating native desktop applications via `agent-desktop` snapshots and ref actions. Do not use for web browser automation (route to aside-browser or agent-browser) or full multi-agent terminal multiplexing (route to herdr). Triggers on: agent-desktop, vercel agent desktop, desktop computer use cli, accessibility tree computer use, native app ref automation.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream ships a Rust CLI, C library, and npm package (`agent-desktop`) using native OS accessibility trees on macOS, Windows, and Linux.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/vercel-labs/agent-desktop
  upstream_commit: 5cea3a7d4a06193191602e34b11f61e2d70ddbd6
  pinned_at: "2026-12-17"
---
# Agent Desktop (`vercel-labs/agent-desktop`)

Source-pinned operator guide for `vercel-labs/agent-desktop` (`Apache-2.0`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate vercel-labs/agent-desktop (Apache-2.0), Vercel Labs' OS accessibility-tree computer-use CLI and C library for macOS, Windows, and Linux that returns structured JSON UI trees with element refs so AI agents click, type, and verify desktop apps without pixel matching or vision-only guessing. Use when automating native desktop applications via `agent-desktop` snapshots and ref actions. Do not use for web browser automation (route to aside-browser or agent-browser) or full multi-agent terminal multiplexing (route to herdr). Triggers on: agent-desktop, vercel agent desktop, desktop computer use cli, accessibility tree computer use, native app ref automation.
- **License & Boundary**: `Apache-2.0`; keep zero upstream Rust/C/npm binaries vendored in `jeo-skills`. Snapshots, clipboard reads, screenshots, and command output can capture private desktop content — keep them out of public logs, respect macOS Accessibility permissions, and gate desktop clicks/typing/installs with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Check `agent-desktop` CLI availability and OS accessibility prerequisites (`CONCEPTS.md`) before installing via npm or building from Cargo**
3. **Prefer accessibility-tree JSON snapshots with element refs over raw full-screen pixel screenshots; re-snapshot after every UI state transition so refs never go stale**
4. **Treat desktop snapshots, clipboard reads, and screenshots as sensitive private content — never paste them into public logs, PRs, or external prompts without redaction**
5. **Scope automation strictly to the target application/window and verify each ref target before clicking, typing, or triggering destructive OS actions**
6. **Gate `npm install -g agent-desktop`, Cargo builds, macOS Accessibility permission changes, and live desktop input actions with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
