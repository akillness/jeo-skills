# Upstream Provenance: `jongwooish/Claude-Squeeze`

- **Repository**: <https://github.com/jongwooish/Claude-Squeeze>
- **Pinned Commit**: `4495cf9c501cb000d95bd3719126f0d1a8d5f7d2` (`2026-11-24`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/jongwooish/Claude-Squeeze`
- Supported runtimes: cargo
- Primary target: Claude Code, Codex, and MCP agent environments

## Key Architecture & Concepts

- **Focus**: Operate jongwooish/Claude-Squeeze, a zero-dependency Rust CLI and Claude Code hook that compresses long terminal outputs by up to 95%. Use when running verbose build tools, massive test suites, or package managers to catch noisy outputs, preserve error stack traces with contextual lines, and prevent terminal flood from blowing Claude's context window. Do not use for semantic document summarization (route to prompt-engineering). Triggers on: claude-squeeze, squeeze, compress terminal output, token saver claude, terminal noise filter, log compression hook.
- **Safe Operation**: Verified offline preflight validation with SHA-256 integrity audits.
- **Boundaries**: Strictly gate external network execution, privilege escalation, or destructive deletion.
