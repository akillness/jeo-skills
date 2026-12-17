---
name: security-audit-skill
description: >
  Operate cloudflare/security-audit-skill (MIT), Cloudflare's multi-phase coding-agent security audit skill (seeding Cloudflare's vulnerability discovery harness) that runs whole-codebase audits, branch-vs-main CI security reviews, threat models, and a six-phase isolated-agent verification workflow producing independently verified, machine-readable findings with attack paths and fixes. Use when auditing authorized/owned repositories in a disposable container or VM. Do not use for unauthorized external targets or active exploitation (route authorized external bug bounty to claude-bughunter, blue-team detection rules to agentic-attack-detections). Triggers on: cloudflare security audit skill, security-audit-skill, multi-phase security audit, six-phase security audit, vulnerability discovery harness.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream requires Node.js 18+, git, a subagent-capable coding harness (Claude Code, Codex, OpenCode, Copilot, Pi/Antigravity), and strongly recommends Docker/Podman container isolation.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/cloudflare/security-audit-skill
  upstream_commit: 0f8d276b99c3d6ad50bd37c919d8ee76f92c5ba9
  pinned_at: "2026-12-17"
---
# Cloudflare Security Audit Skill (`cloudflare/security-audit-skill`)

Source-pinned operator guide for `cloudflare/security-audit-skill` (`MIT`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate cloudflare/security-audit-skill (MIT), Cloudflare's multi-phase coding-agent security audit skill (seeding Cloudflare's vulnerability discovery harness) that runs whole-codebase audits, branch-vs-main CI security reviews, threat models, and a six-phase isolated-agent verification workflow producing independently verified, machine-readable findings with attack paths and fixes. Use when auditing authorized/owned repositories in a disposable container or VM. Do not use for unauthorized external targets or active exploitation (route authorized external bug bounty to claude-bughunter, blue-team detection rules to agentic-attack-detections). Triggers on: cloudflare security audit skill, security-audit-skill, multi-phase security audit, six-phase security audit, vulnerability discovery harness.
- **License & Boundary**: `MIT`; keep zero upstream audit scripts or container files vendored in `jeo-skills`. Always scope audits strictly to repositories the user owns or is explicitly authorized to inspect; start the agent OUTSIDE the target repository (so untrusted repo instructions are not auto-loaded), run inside a disposable container/VM with read-only repo mount and no home-dir mount, and gate agent fan-out cost/time, advisory lookups, dependency fetches, and sandbox PoC execution with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Verify authorization scope (owned or explicitly permitted repository only) and NEVER launch the auditing agent from inside an untrusted target repo directory (start outside so repo-local agent instructions/hooks cannot hijack the harness)**
3. **Isolate untrusted codebases inside a disposable container or VM (Docker/Podman/Cloudflare Containers per `containers/README.md`) with the target repo mounted read-only, a single writable output directory, no home-directory mount, and egress restricted to the model provider**
4. **When installing the upstream skill into a harness, resolve symlinks with `cp -rL ~/src/security-audit-skill/skills/security-audit <skills-dir>/security-audit` rather than symlinking a live clone (`plan-units.cjs` warns on symlinks/dirty clones)**
5. **Present the audit plan, sub-agent count, estimated runtime (20–40 min small / 1–2.5 hr medium), and token cost before launching sub-agents; treat default static findings as strong leads requiring independent verification (and run twice + merge for high-stakes code)**
6. **Gate `git clone`, skill directory copies, container launches, sub-agent fan-out spend, public advisory lookups, and dependency source fetches with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
