---
name: herdr
description: >
  Operate herdrdev/herdr (Apache-2.0), the zero-Electron single-binary Rust terminal runtime and daemon that hosts multiple coding agents (Claude Code, Codex, Cursor, OpenCode, Grok) across local and SSH machines in one window with detach/reattach (`ctrl+b q`), live working/blocked/idle pane states, tmux-style keyboard + mouse splits, plugins, and a CLI/socket API for agent-to-agent coordination. Use when managing parallel coding-agent terminals, monitoring blocked panes, or orchestrating agents across local and SSH hosts via `herdr`. Do not use for Electron chat-room bot teams (route to openmausbot) or Git worktree PR review boards (route to orca). Triggers on: herdr, herdrdev, coding agent terminal runtime, multi-agent panes, herdr socket api.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream is a single zero-Electron Rust binary (`herdr`) supporting macOS, Linux, and Windows (plus SSH remote machines) with tmux-style keys, mouse splits, plugins, and socket API.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/herdrdev/herdr
  upstream_commit: fc0f99a5c54e40e60270c4f91c20ebaef03bb924
  pinned_at: "2026-12-17"
---
# Herdr (`herdrdev/herdr`)

Source-pinned operator guide for `herdrdev/herdr` (`Apache-2.0`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate herdrdev/herdr (Apache-2.0), the zero-Electron single-binary Rust terminal runtime and daemon that hosts multiple coding agents (Claude Code, Codex, Cursor, OpenCode, Grok) across local and SSH machines in one window with detach/reattach (`ctrl+b q`), live working/blocked/idle pane states, tmux-style keyboard + mouse splits, plugins, and a CLI/socket API for agent-to-agent coordination. Use when managing parallel coding-agent terminals, monitoring blocked panes, or orchestrating agents across local and SSH hosts via `herdr`. Do not use for Electron chat-room bot teams (route to openmausbot) or Git worktree PR review boards (route to orca). Triggers on: herdr, herdrdev, coding agent terminal runtime, multi-agent panes, herdr socket api.
- **License & Boundary**: `Apache-2.0`; keep zero upstream Rust source, release binaries, or plugins vendored in `jeo-skills`. Remember that after a machine/server reboot `herdr` restores saved layout and resumes supported sessions but original OS processes do not survive; gate `curl -fsSL https://herdr.dev/install.sh | sh`, `brew install herdr`, SSH host connections, plugin installs, and cross-pane agent prompts with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Check `herdr` binary availability (`brew install herdr`, `mise use -g herdr`, or verified release binaries) before invoking any remote shell installer**
3. **Launch `herdr` in the target project directory, use tmux-style prefix keys (`ctrl+b q` to detach, `herdr` to reattach) or mouse splits, and monitor per-pane `working` / `blocked` / `idle` status to unblock stuck agents promptly**
4. **When combining local and remote SSH machines in one window, verify SSH host trust and note that session state restores layout/resumable agents across reboots while raw background processes do not survive server restarts**
5. **For agent-to-agent orchestration via the `herdr` CLI and socket API, keep pane spawning and cross-agent prompting bounded and auditable so agents do not enter infinite prompt loops**
6. **Gate installer execution (`install.sh`/`install.ps1`/`brew install herdr`), daemon startup, SSH remote connections, marketplace plugin installs, and autonomous multi-pane spawning with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
