# Upstream Provenance: `khendzel/skills-janitor`

- **Repository**: <https://github.com/khendzel/skills-janitor>
- **Pinned Commit**: `4b42f391fd537b791d1c09c7825be0bc641fd41c` (`2026-09-30`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/khendzel/skills-janitor`
- Supported runtimes: sh
- Primary target: Claude Code, Codex, and MCP agent environments

## Key Architecture & Concepts

- **Focus**: Operate khendzel/skills-janitor, a zero-dependency context pruner and security audit utility for Claude Code skills, subagents, and MCP servers. Use when auditing installed skills for prompt injection risks, measuring wasted context tokens loaded at session startup, and safely removing unused skills or subagents. Do not use for general file deletion. Triggers on: skills-janitor, skill janitor, clean claude skills, audit mcp servers, prune agent skills, token waste claude code.
- **Safe Operation**: Verified offline preflight validation with SHA-256 integrity audits.
- **Boundaries**: Strictly gate external network execution, privilege escalation, or destructive deletion.
