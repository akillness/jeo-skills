---
name: snyk-agent-scan
description: >
  Operate snyk/agent-scan, Snyk's official security scanner for AI agents, MCP servers, and agent skills. Use when auditing already installed skills, configuration files, and live MCP server manifests for known CVEs, malicious dependencies, dangerous tool permissions, and prompt injection vulnerabilities. Do not use for application container image scanning (route to snyk-cli). Triggers on: snyk-agent-scan, snyk agent scan, mcp security audit, scan installed skills, agent vulnerability scanner, snyk toxic skills.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Operates alongside Claude Code, Codex, and modern AI coding agent harnesses.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/snyk/agent-scan
  upstream_commit: e9cedaf1b3f4868c7962610efbfed95d87ffab51
  pinned_at: "2026-11-30"
---
# Snyk Agent Scan (`snyk/agent-scan`)

Source-pinned operator guide for `snyk/agent-scan` (Apache-2.0), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate snyk/agent-scan, Snyk's official security scanner for AI agents, MCP servers, and agent skills. Use when auditing already installed skills, configuration files, and live MCP server manifests for known CVEs, malicious dependencies, dangerous tool permissions, and prompt injection vulnerabilities. Do not use for application container image scanning (route to snyk-cli). Triggers on: snyk-agent-scan, snyk agent scan, mcp security audit, scan installed skills, agent vulnerability scanner, snyk toxic skills.
- Triggers on: snyk-agent-scan, snyk, mcp-security, skill-audit, vulnerability-scanner, agentic-security, toxic-skills.
- Boundary: Gate all mutating system commands, network egress, and irreversible file removals with user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Install Snyk Agent Scan: `pip install snyk-agent-scan` or run via Python 3.10+**
3. **Audit installed MCP servers and skills: `snyk-agent-scan audit --all`**
4. **Inspect detected ToxicSkills heuristics, privilege escalation flags, and vulnerable dependencies**
5. **Gate execution of MCP tools that request dangerous filesystem or network access without boundaries**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
