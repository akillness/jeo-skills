# Upstream Provenance: `alexgreensh/token-optimizer`

- **Repository**: <https://github.com/alexgreensh/token-optimizer>
- **Pinned Commit**: `622ad74584d21e407f6c5b5c67caabb4e988e46a` (`2026-12-01`)
- **License**: `NOASSERTION`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/alexgreensh/token-optimizer`
- Supported runtimes: python3
- Primary target: Claude Code, Codex, and MCP agent environments

## Key Architecture & Concepts

- **Focus**: Operate alexgreensh/token-optimizer, an advanced context diagnostic and token optimizer for long-running Claude coding sessions. Use when debugging ghost tokens, preventing context compaction quality decay, profiling conversation turn bloat, and recovering lost prompt cache stability. Do not use for raw terminal pipe compression (route to claude-squeeze). Triggers on: token-optimizer, ghost tokens, context compaction, claude token waste, context quality decay, prompt cache optimization.
- **Safe Operation**: Verified offline preflight validation with SHA-256 integrity audits.
- **Boundaries**: Strictly gate external network execution, privilege escalation, or destructive deletion.
