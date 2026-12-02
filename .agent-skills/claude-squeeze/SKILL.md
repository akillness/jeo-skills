---
name: claude-squeeze
description: >
  Operate jongwooish/Claude-Squeeze, a zero-dependency Rust CLI and Claude Code hook that compresses long terminal outputs by up to 95%. Use when running verbose build tools, massive test suites, or package managers to catch noisy outputs, preserve error stack traces with contextual lines, and prevent terminal flood from blowing Claude's context window. Do not use for semantic document summarization (route to prompt-engineering). Triggers on: claude-squeeze, squeeze, compress terminal output, token saver claude, terminal noise filter, log compression hook.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Operates alongside Claude Code, Codex, and modern AI coding agent harnesses.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/jongwooish/Claude-Squeeze
  upstream_commit: 4495cf9c501cb000d95bd3719126f0d1a8d5f7d2
  pinned_at: "2026-11-24"
---
# Claude Squeeze (`jongwooish/Claude-Squeeze`)

Source-pinned operator guide for `jongwooish/Claude-Squeeze` (MIT), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate jongwooish/Claude-Squeeze, a zero-dependency Rust CLI and Claude Code hook that compresses long terminal outputs by up to 95%. Use when running verbose build tools, massive test suites, or package managers to catch noisy outputs, preserve error stack traces with contextual lines, and prevent terminal flood from blowing Claude's context window. Do not use for semantic document summarization (route to prompt-engineering). Triggers on: claude-squeeze, squeeze, compress terminal output, token saver claude, terminal noise filter, log compression hook.
- Triggers on: claude-squeeze, terminal-compression, rust-cli, token-saver, claude-code-hook, build-log-filter, context-preservation.
- Boundary: Gate all mutating system commands, network egress, and irreversible file removals with user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Install `squeeze` binary via `cargo install --path .` or standalone binary installation**
3. **Pipe verbose commands directly: `<command> 2>&1 | squeeze compress`**
4. **Enable Sentinel Claude Code hooks to automatically compress Bash tool outputs before they enter the model context**
5. **Recover uncompressed original output on demand using `squeeze expand <id>`**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
