---
name: 100x-engineer
description: >
  Operate DeadInternetStudios/100x-engineer-skill (100x), a coding-agent skill that turns prompts into formally verified, production-ready code by stating state, transitions, preconditions, postconditions, invariants and liveness for small blocks, checking every reachable state, and keeping a stale-aware verification ledger in the repo. Use when a substantial task deserves a plan, exhaustive small-block checks, multi-round review and a shipped PR. Do not use for one-line fixes, simple questions, or guaranteed productivity metrics; route small edits to debugging or code-refactoring and formal methods research to testing. Triggers on: 100x, 100x engineer, formally verified code, verification ledger, 100x-setup, 100x-overnight, DeadInternetStudios.
allowed-tools: Read Glob Grep Bash
compatibility: Node.js 22+ with Claude Code, Cursor, Codex or Pi. Preflight runs offline in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/DeadInternetStudios/100x-engineer-skill
  upstream_commit: b3e610e494efe59ba4a1c1391d8e7e6d8094d38c
  pinned_at: "2026-11-30"
---
# 100x Engineer (`DeadInternetStudios/100x-engineer-skill`)

Source-pinned operator guide for `DeadInternetStudios/100x-engineer-skill` (MIT), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate DeadInternetStudios/100x-engineer-skill (100x), a coding-agent skill that turns prompts into formally verified, production-ready code by stating state, transitions, preconditions, postconditions, invariants and liveness for small blocks, checking every reachable state, and keeping a stale-aware verification ledger in the repo. Use when a substantial task deserves a plan, exhaustive small-block checks, multi-round review and a shipped PR. Do not use for one-line fixes, simple questions, or guaranteed productivity metrics; route small edits to debugging or code-refactoring and formal methods research to testing. Triggers on: 100x, 100x engineer, formally verified code, verification ledger, 100x-setup, 100x-overnight, DeadInternetStudios.
- Triggers on: 100x,formal-verification,code-quality,verification-ledger,agent-skill,production-ready.
- Route out where appropriate to specialized ecosystem tools.

## Instructions

1. **Run offline preflight first** to confirm tool availability and pinned file integrity:
   ```bash
   python3 scripts/preflight.py --json
   ```

2. **Verify installation channels & environment prerequisites**:
   - Official repository: `git clone https://github.com/DeadInternetStudios/100x-engineer-skill`
   - Upstream commit pin: `b3e610e494efe59ba4a1c1391d8e7e6d8094d38c` (2026-11-30)
   - Upstream license: `MIT`

3. **Execute verified workflows & operations**:
   - Follow verified operator patterns documented in [references/upstream.md](references/upstream.md).
   - Maintain strict boundaries: verify sensitive mutations, respect credential boundaries, and isolate production environments.

4. **Gate sensitive mutating operations & respect boundaries**:
   - Gate mutating and external API publishing actions with explicit confirmation.
   - Never expose API tokens, credentials, or private data across unauthenticated endpoints.

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
