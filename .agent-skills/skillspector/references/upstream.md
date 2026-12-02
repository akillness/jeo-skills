# Upstream Provenance: `NVIDIA/SkillSpector`

- **Repository**: <https://github.com/NVIDIA/SkillSpector>
- **Pinned Commit**: `6fbea4d5f2500435ae0cd66ee9ca794d89afe927` (`2026-12-01`)
- **License**: `Apache-2.0`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/NVIDIA/SkillSpector`
- Supported runtimes: python3
- Primary target: Claude Code, Codex, and MCP agent environments

## Key Architecture & Concepts

- **Focus**: Operate NVIDIA/SkillSpector, an enterprise security scanner for AI agent skills and tools. Use when vetting Claude Code, Codex, and MCP skills before installation to detect malicious code execution, prompt injection, data exfiltration, reverse shells, and supply-chain vulnerabilities. Do not use for application runtime monitoring (route to observability). Triggers on: skillspector, nvidia skillspector, skill security scanner, pre-install skill check, scan mcp skill, agent skill pentest.
- **Safe Operation**: Verified offline preflight validation with SHA-256 integrity audits.
- **Boundaries**: Strictly gate external network execution, privilege escalation, or destructive deletion.
