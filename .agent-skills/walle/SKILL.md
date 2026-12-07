---
name: walle
description: >
  Operate sidharthrajaram/walle, a local macOS 13+ Swift CLI and menu bar app (WalleBar) that cleans up coding-agent exhaust left behind by Claude Code and Codex such as undo snapshots, scratch clones in /tmp, stale task worktrees, and half-written git packs. Use when reviewing recoverable disk space (`walle review`), recording persistent keep/skip rules (`walle note`), or monitoring agent artifact buildup locally without third-party cloud services. Do not use on Linux/Windows servers or for general Docker pruning. Triggers on: walle, WalleBar, agent cleanup, clean up claude code artifacts, codex disk cleanup, walle review, walle note.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream targets macOS 13+ (Apple silicon or Intel) built with Swift 5.10.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/sidharthrajaram/walle
  upstream_commit: d712dafd46adfdeaf2d13bc8d9a8c9a54b332339
  pinned_at: "2026-12-04"
---
# walle (`sidharthrajaram/walle`)

Source-pinned operator guide for `sidharthrajaram/walle` (MIT), providing verified setup workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate sidharthrajaram/walle, a local macOS 13+ Swift CLI and menu bar app (WalleBar) that cleans up coding-agent exhaust left behind by Claude Code and Codex such as undo snapshots, scratch clones in /tmp, stale task worktrees, and half-written git packs. Use when reviewing recoverable disk space (`walle review`), recording persistent keep/skip rules (`walle note`), or monitoring agent artifact buildup locally without third-party cloud services. Do not use on Linux/Windows servers or for general Docker pruning. Triggers on: walle, WalleBar, agent cleanup, clean up claude code artifacts, codex disk cleanup, walle review, walle note.
- Boundary: Gate remote installer scripts (`curl ... install.sh | bash`), file deletions during `walle review`, and menu bar app installations (`~/Applications`) with explicit user confirmation. Never auto-delete unpushed git changes or active worktrees.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Confirm macOS 13+ environment and inspect upstream `install.sh` or build from source with Xcode Command Line Tools (`Package.swift`)**
3. **Record protected paths and retention preferences before cleaning: `walle note "keep everything in ..."` or `walle note --file <notes.md>`**
4. **Run interactive item-by-item cleanup with `walle review`, verifying each artifact is idle and has no unpushed git state**
5. **Optionally enable the `WalleBar` menu bar monitor in `~/Applications` to watch recurring agent disk buildup**
6. **Gate installer execution and every destructive file removal behind explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
