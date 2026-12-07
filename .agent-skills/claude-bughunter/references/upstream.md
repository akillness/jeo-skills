# Upstream Provenance: `elementalsouls/Claude-BugHunter`

- **Repository**: <https://github.com/elementalsouls/Claude-BugHunter>
- **Pinned Commit**: `82f130667e74cbe6cb41430df3c3e3f5fbc75628` (`2026-12-07`, `v2.1.0`)
- **License**: Dual-licensed — `MIT` (`LICENSE`, code: `.py`, `.sh`) and `CC-BY-4.0` (`LICENSE-CONTENT`, documentation, skill methodology, wordlists, regex catalogs, severity rubrics; credit **Sachin Sharma / Claude-BugHunter**)
- **Primary Interface**: `workflow`

## Installation Channels

- **Option A — Claude Code plugin**: `/plugin marketplace add elementalsouls/Claude-BugHunter` followed by `/plugin install claude-bughunter@elementalsouls` (namespaced under `claude-bughunter:`; HackerOne API credentials are optional and only needed for private programs/reports).
- **Option B — Copy install from pinned clone**: `git clone https://github.com/elementalsouls/Claude-BugHunter.git` then `bash scripts/install.sh` (macOS/Linux) or `pwsh ./scripts/install.ps1` (Windows) into `~/.claude/` / `%USERPROFILE%\.claude\`, including the `hunt` engagement scaffolder.
- **Standalone CLI (`cbh`)**: `pipx install claude-bughunter` (supports `cbh scope import` for fail-closed `scope.md` generation from HackerOne, Bugcrowd, Intigriti, YesWeHack, or pasted text).

## Key Architecture & Safety Boundaries

- **Four-Layer Workflow**:
  1. **Think** (`bb-methodology`, `redteam-mindset`): 5-phase non-linear workflow and operator discipline.
  2. **Hunt webapps** (58 `hunt-*` skills from 681 disclosed reports across 24 vulnerability classes): per-class detection patterns, payloads, bypass tables, and chain templates.
  3. **Hit the perimeter**: Enterprise platform matrices (M365/Entra, Okta, vCenter, SSL-VPN appliances, SharePoint, cloud IAM) plus Burp MCP and HackerOne MCP integrations.
  4. **Ship it** (`triage-validation`, reporting, `evidence-hygiene`): 7-Question Gate, VRT-aware severity, OOS rebuttals, and PII redaction.
- **Authorized-Use & External-Surface-Only Policy (`SECURITY.md`)**: Intended strictly for owned assets, explicit in-scope bug-bounty targets, signed pentest RoE, CTFs, or synthetic labs (DVWA, OWASP Juice Shop, Hacker101). Excludes 0-day weaponization, post-exploitation, persistence, lateral movement, C2/malware, and unauthorized mass scanning. Ambiguous or unverified impact defaults to `DOWNGRADE` or `CHAIN REQUIRED`.
