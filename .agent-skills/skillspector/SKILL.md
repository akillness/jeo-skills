---
name: skillspector
description: >
  Operate NVIDIA/SkillSpector, an enterprise security scanner for AI agent skills and tools. Use when vetting Claude Code, Codex, and MCP skills before installation to detect malicious code execution, prompt injection, data exfiltration, reverse shells, and supply-chain vulnerabilities. Do not use for application runtime monitoring (route to observability). Triggers on: skillspector, nvidia skillspector, skill security scanner, pre-install skill check, scan mcp skill, agent skill pentest.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Operates alongside Claude Code, Codex, and modern AI coding agent harnesses.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/NVIDIA/SkillSpector
  upstream_commit: 6fbea4d5f2500435ae0cd66ee9ca794d89afe927
  pinned_at: "2026-12-01"
---
# Skillspector (`NVIDIA/SkillSpector`)

Source-pinned operator guide for `NVIDIA/SkillSpector` (Apache-2.0), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate NVIDIA/SkillSpector, an enterprise security scanner for AI agent skills and tools. Use when vetting Claude Code, Codex, and MCP skills before installation to detect malicious code execution, prompt injection, data exfiltration, reverse shells, and supply-chain vulnerabilities. Do not use for application runtime monitoring (route to observability). Triggers on: skillspector, nvidia skillspector, skill security scanner, pre-install skill check, scan mcp skill, agent skill pentest.
- Triggers on: skillspector, nvidia, skill-security, static-analysis, supply-chain-security, prompt-injection, mcp-scanner.
- Boundary: Gate all mutating system commands, network egress, and irreversible file removals with user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Clone or install `NVIDIA/SkillSpector`: `pip install -e .` or run via Python 3.10+**
3. **Scan skill directories before deployment: `skillspector scan --path /path/to/skill`**
4. **Review static analysis AST findings, regex patterns for data exfiltration, and dangerous system calls**
5. **Gate installation of skills failing high-severity security rules**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
