# Upstream Provenance: `erkamyaman/sleepytoken`

- **Repository**: <https://github.com/erkamyaman/sleepytoken>
- **Pinned Commit**: `463727717270cefed666bf1b0ca329c565f80bf7` (`2026-12-10`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Homebrew tap (macOS/Linux): `brew install erkamyaman/tap/sleepytoken`
- npm global CLI: `npm install -g sleepytoken`
- Cargo build from crates.io (Rust 1.97+, Edition 2024): `cargo install sleepytoken`
- Source checkout: `git clone https://github.com/erkamyaman/sleepytoken.git`

## Key Architecture & Concepts

- **Mine → Pick → Grill → Build Loop**: Scans local agent sessions (Claude, Codex, Gemini), Markdown/Obsidian vaults, TODO comments, GitHub issues (`gh`), and optional Notion/Linear/Jira feeds (redacting keys, tokens, passwords, and emails locally before ranking), picks feasible overnight tasks, grills decisions into `SPEC.md`, and runs installed headless CLIs in parallel.
- **Quota-Aware Multi-Agent Handoff**: Tracks per-agent usage/reset windows, saves in-progress work into `NOTES.md` when an agent hits its quota limit, hands off to another available agent, and resumes when the original window resets (`caffeinate` keeps macOS awake overnight).
- **Morning Audit Trail**: Writes `REPORT.md`, `events.jsonl`, and per-task `TASK.md`/`GRILL.md`/`SPEC.md`/`NOTES.md` under `~/sleepytoken/<date>/` for inspection with `sleepytoken report` and `sleepytoken replay`.
- **Boundaries**: Disable paid overage billing before overnight runs, confirm `sources.markdown` and `sleepytoken ideas` output first, and gate installs, external API tokens, and `sleepytoken run` launches with explicit user confirmation.
