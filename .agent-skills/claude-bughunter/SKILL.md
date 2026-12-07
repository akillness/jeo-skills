---
name: claude-bughunter
description: >
  Operate elementalsouls/Claude-BugHunter, a Claude Code skill bundle (85 skills, 16 slash commands, 681 disclosed-report patterns across 24 vulnerability classes, enterprise perimeter matrices, Burp/HackerOne MCP integration, and the cbh CLI) for authorized bug-bounty hunting and external red-team assessments. Use when installing the Claude Code plugin or cbh runner, importing fail-closed program scopes (cbh scope import), running structured recon/hunt/triage/reporting workflows with the 7-Question Gate and evidence-hygiene PII redaction, or evaluating authorized targets with explicit written RoE. Do not use for blue-team SIEM/Suricata/Sigma detection engineering (route to agentic-attack-detections) or unauthorized targets. Triggers on: claude-bughunter, Claude-BugHunter, cbh CLI, bug bounty skill bundle, HackerOne Bugcrowd triage, 7-Question Gate, burp mcp bug hunting.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream runs as a Claude Code plugin, clone copy install (macOS/Linux/Windows), or standalone Python cbh CLI (pipx).
license: MIT AND CC-BY-4.0
metadata:
  version: "1.0.0"
  source: https://github.com/elementalsouls/Claude-BugHunter
  upstream_commit: 82f130667e74cbe6cb41430df3c3e3f5fbc75628
  pinned_at: "2026-12-07"
---
# Claude-BugHunter (`elementalsouls/Claude-BugHunter`)

Source-pinned operator guide for `elementalsouls/Claude-BugHunter` (v2.1.0, dual-licensed `MIT` code / `CC-BY-4.0` content), providing verified installation workflows, authorized-use and external-surface boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate elementalsouls/Claude-BugHunter, a Claude Code skill bundle (85 skills, 16 slash commands, 681 disclosed-report patterns across 24 vulnerability classes, enterprise perimeter matrices, Burp/HackerOne MCP integration, and the cbh CLI) for authorized bug-bounty hunting and external red-team assessments. Use when installing the Claude Code plugin or cbh runner, importing fail-closed program scopes (cbh scope import), running structured recon/hunt/triage/reporting workflows with the 7-Question Gate and evidence-hygiene PII redaction, or evaluating authorized targets with explicit written RoE. Do not use for blue-team SIEM/Suricata/Sigma detection engineering (route to agentic-attack-detections) or unauthorized targets. Triggers on: claude-bughunter, Claude-BugHunter, cbh CLI, bug bounty skill bundle, HackerOne Bugcrowd triage, 7-Question Gate, burp mcp bug hunting.
- Boundary: Strictly authorized assets only — assets you own, explicit in-scope bug-bounty programs, signed pentest RoE, CTFs, or synthetic lab targets. Covers the **external attack surface only** and excludes 0-day weaponization, post-exploitation, persistence, lateral movement, C2/malware, and unauthorized mass scanning. Gate Claude Code plugin installs, `scripts/install.sh` copies into `~/.claude/`, `pipx install claude-bughunter`, HackerOne API credentials, and any active target testing with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Verify written authorization and generate a fail-closed `scope.md` via `cbh scope import` before any recon or active target testing**
3. **Choose an approved installation path (and gate installation writes with user confirmation):**
   - Option A (Claude Code plugin): `/plugin marketplace add elementalsouls/Claude-BugHunter` then `/plugin install claude-bughunter@elementalsouls` (HackerOne API username/token are optional; leave blank for public tools).
   - Option B (pinned clone copy install): clone `elementalsouls/Claude-BugHunter` and run `bash scripts/install.sh` (macOS/Linux) or `pwsh ./scripts/install.ps1` (Windows) to install skills, slash commands, and the `hunt` engagement scaffolder.
   - Standalone CLI runner: `pipx install claude-bughunter` for the terminal-native `cbh` CLI.
4. **Follow the four-layer operational workflow (`bb-methodology` / `redteam-mindset` -> `hunt-*` web/enterprise chains -> `triage-validation` 7-Question Gate -> `evidence-hygiene` PII redaction and VRT-aware reporting), defaulting to `DOWNGRADE` or `CHAIN REQUIRED` whenever impact cannot be proven strictly within scope**
5. **Gate plugin installs, `~/.claude/` copy writes, `pipx` installs, HackerOne/Burp MCP credentials, and every active scan or HTTP request with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
