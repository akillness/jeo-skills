---
name: artex
description: >
  AI autonomous penetration testing and offensive security system using BaaRai/ARTEX. Coordinates reconnaissance, API security audits, patch diffing, code auditing, and exploit payload generation across automated security pipelines.
allowed-tools: Bash Read Write Edit Glob Grep
metadata:
  version: 1.0.0
  source: https://github.com/BaaRai/ARTEX
---

# ARTEX — Autonomous Penetration Testing Platform

Self-hosted, LLM-driven multi-agent offensive security platform from `BaaRai/ARTEX`. Built as a single Go binary with an embedded Next.js UI and PostgreSQL, ARTEX pairs a shared asset graph with a per-task exploration graph, captures live traffic through a recording MITM proxy, and enforces scope rules, human-in-the-loop approvals, argv-prefix rules, and token/turn budgets.

## When to use this skill

- Authorized penetration testing and red/purple-team exercises with written scope.
- Coordinated reconnaissance, API security auditing, patch diffing, source code auditing, and evidence-backed finding verification.
- Deploying or configuring a self-hosted ARTEX instance via Docker Compose or a local Go build.
- Routing focused tasks to the specialized sub-skills bundled under `skills/`.

## Workflow

1. Confirm written authorization scope and isolated lab or container boundaries before touching any target.
2. Inspect `.env.example`, `docker-compose.yml`, and Go (`>=1.26`) / Docker prerequisites before running `install.sh` or `docker compose up -d --build`.
3. Visit `http://localhost:8787/setup` using the one-time setup token from container logs (`docker compose logs artex | grep "Setup token"`), then configure LLM profiles, scope/deny rules, approval gates, and token/turn budgets.
4. Dispatch specialized security workflows to the appropriate sub-skill under `skills/`.
5. Bind every finding to captured HTTP traffic or reproducible lab evidence and verify before reporting.

## Bundled Sub-Skills

- [skills/api-recon/SKILL.md](skills/api-recon/SKILL.md) — SPA/MPA API surface discovery and preload/runtime harvesting.
- [skills/api-security/SKILL.md](skills/api-security/SKILL.md) — Authorized API security testing workflows.
- [skills/bbot-recon/SKILL.md](skills/bbot-recon/SKILL.md) — Asset discovery and BBOT reconnaissance ingestion.
- [skills/codeaudit/SKILL.md](skills/codeaudit/SKILL.md) — Source code security auditing.
- [skills/edr-bypass-re/SKILL.md](skills/edr-bypass-re/SKILL.md) — Isolated-lab endpoint defense telemetry analysis.
- [skills/patch-diff/SKILL.md](skills/patch-diff/SKILL.md) — Security patch diffing and root-cause analysis.
- [skills/php2shell/SKILL.md](skills/php2shell/SKILL.md) — Lab-first PHP `session.upload_progress` LFI-to-RCE verification.
- [skills/playwright-cli/SKILL.md](skills/playwright-cli/SKILL.md) — Browser automation CLI for interactive web workflows.
- [skills/rea/SKILL.md](skills/rea/SKILL.md) — Reverse-engineering assistance.
- [skills/scopesentry/SKILL.md](skills/scopesentry/SKILL.md) — ScopeSentry reconnaissance integration.
- [skills/third-party-code-review/SKILL.md](skills/third-party-code-review/SKILL.md) — Third-party dependency and codebase security review.

## Rules & Constraints

- Operate strictly in authorized engagements and isolated lab VMs; never target unowned or out-of-scope hosts.
- Gate Docker/Go builds, container launches, and lab PoC execution with explicit user confirmation.
- Keep human-in-the-loop approvals, scope/deny lists, and token/turn budgets enabled.
- Never pipe unverified remote installers to a shell; use distro packages or official documented installation steps.

## References

- [README.md](README.md) — Architecture, multi-provider worker rotation, and deployment guide.
- [SECURITY.md](SECURITY.md) — Security policy and disclosure guidance.
- [install.sh](install.sh) — Interactive Docker Compose and local Go build helper.
