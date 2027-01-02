---
name: artex
description: "AI autonomous penetration testing and offensive security system using BaaRai/ARTEX. Coordinates reconnaissance, API security audits, patch diffing, code auditing, and exploit payload generation across automated security pipelines."
license: "AGPL-3.0"
metadata:
  source: "https://github.com/BaaRai/ARTEX"
  vendored: "false"
---

# ARTEX

Clean-room operator guide for [BaaRai/ARTEX](https://github.com/BaaRai/ARTEX).

> **License & safety boundary:** Upstream ARTEX is licensed under **AGPL-3.0** and includes offensive-security tooling and exploit PoCs. This catalog entry vendors **zero** upstream source code, sub-skills, binaries, or exploit PoCs. Use strictly for authorized security testing with written scope approval.

## When to use

- Planning or operating authorized reconnaissance, API security audits, patch diffing, or code audits using an external ARTEX installation.
- Checking local prerequisites and authorization gates before touching an external ARTEX checkout.

## Workflow

1. Confirm written authorization, target scope, rate limits, and isolated environment before any testing.
2. Run `python3 -B scripts/preflight.py --json` for offline readiness checks without executing upstream code.
3. Clone `https://github.com/BaaRai/ARTEX` into an isolated workspace outside this catalog only when AGPL-3.0 terms are accepted.
4. Keep TLS verification enabled unless testing an explicitly authorized self-signed lab target.

## Guardrails

- Do not vendor AGPL-3.0 code or exploit PoCs into this MIT-licensed catalog.
- Never scan, exploit, or probe targets without explicit authorization.
- Never disable TLS certificate validation globally or commit captured credentials/evidence.
