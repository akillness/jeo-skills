# Upstream Provenance: `musistudio/claude-code-router`

- **Repository**: <https://github.com/musistudio/claude-code-router>
- **Pinned Commit**: `6b6ca0cbc47398fb95d55cf01cc5734d45da1130` (`2026-11-21`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/musistudio/claude-code-router`
- Supported runtimes: node, npm
- Primary target: Claude Code, Codex, and MCP agent environments

## Key Architecture & Concepts

- **Focus**: Operate musistudio/claude-code-router, an open-source local control plane and intelligent multi-model router for AI coding agents. Use when directing simple code edits, linting, and boilerplate tasks to fast/cheap models (Claude 3.5 Haiku, DeepSeek V3, Ollama) while reserving heavy architectural reasoning for flagship models (Claude 3.5 Sonnet / Opus). Do not use for reverse proxying raw non-AI HTTP traffic. Triggers on: claude-code-router, model router, ai control plane, cheap model routing, multi-model claude, cost-effective coding agent.
- **Safe Operation**: Verified offline preflight validation with SHA-256 integrity audits.
- **Boundaries**: Strictly gate external network execution, privilege escalation, or destructive deletion.
