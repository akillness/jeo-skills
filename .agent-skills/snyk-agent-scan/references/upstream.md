# Upstream Provenance: `snyk/agent-scan`

- **Repository**: <https://github.com/snyk/agent-scan>
- **Pinned Commit**: `e9cedaf1b3f4868c7962610efbfed95d87ffab51` (`2026-11-30`)
- **License**: `Apache-2.0`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/snyk/agent-scan`
- Supported runtimes: python3
- Primary target: Claude Code, Codex, and MCP agent environments

## Key Architecture & Concepts

- **Focus**: Operate snyk/agent-scan, Snyk's official security scanner for AI agents, MCP servers, and agent skills. Use when auditing already installed skills, configuration files, and live MCP server manifests for known CVEs, malicious dependencies, dangerous tool permissions, and prompt injection vulnerabilities. Do not use for application container image scanning (route to snyk-cli). Triggers on: snyk-agent-scan, snyk agent scan, mcp security audit, scan installed skills, agent vulnerability scanner, snyk toxic skills.
- **Safe Operation**: Verified offline preflight validation with SHA-256 integrity audits.
- **Boundaries**: Strictly gate external network execution, privilege escalation, or destructive deletion.
