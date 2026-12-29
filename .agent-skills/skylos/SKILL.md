---
name: skylos
description: >
  Operate duriantaco/skylos (v5.14.0, Apache-2.0), a local-first static checker and coding-agent
  PR gate that catches dead code, security bugs, hard-coded secrets, vulnerable dependencies,
  AI-code mistakes, and deleted or skipped tests. Use when running skylos . -a, diff-scoped CI
  gates (skylos cicd init --no-upload, skylos cicd gate), coding-agent guardrails (skylos done
  --base main, skylos verify, skylos agent install-hooks), static AI-app defense checks (skylos
  discover, skylos defend), or skylos mcp. Do not use for dynamic LLM red teaming (promptfoo),
  multi-phase isolated-agent audits (security-audit-skill), Rust SAST (safe-anything), two-axis
  PR review (code-review), CVE lookups (cve-mcp-server), Snyk MCP scans (snyk-agent-scan), formal
  proofs (pdd-kit), or writing tests (tdd). Triggers on: skylos, duriantaco/skylos, skylos done,
  skylos verify, skylos defend, coding-agent PR gate, test tampering check, dead code scanner,
  hallucinated package check.
allowed-tools: Read Glob Grep Bash
compatibility: Offline preflight runs in Python 3.10+. Upstream duriantaco/skylos v5.14.0 requires Python >=3.11 (optional extras skylos[llm], skylos[verdict], skylos[dart] with C compiler, skylos[postgres]; Go wheels bundle skylos-go; skylos image scan requires Trivy).
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/duriantaco/skylos
  upstream_commit: 8cbb86e0b57f28d9bc816b64a18d501089c6f01c
  release_tag: "v5.14.0"
  pinned_at: "2026-12-30"
---
# Skylos (`duriantaco/skylos`)

Source-pinned operator guide for [`duriantaco/skylos`](https://github.com/duriantaco/skylos) release `v5.14.0` (commit `8cbb86e0b57f28d9bc816b64a18d501089c6f01c`, `Apache-2.0`). Covers deterministic local/CI scanning, dead-code reachability, coding-agent guardrails (`done`, `verify`, real-time hooks), static AI-app defense scoring (`discover`, `defend`), PR gates, configuration, language-depth limits, and privacy/MCP boundaries. Zero upstream source files, binaries, or images are vendored in `jeo-skills`.

## When to use this skill

- Run local static checks for dead code (`SKY-U*`), security flaws (`SKY-D*`), hard-coded secrets (`SKY-S*`), vulnerable dependencies (`SKY-SCA-*`), quality issues, and AI-code defects (`SKY-L*`) via `skylos . -a`.
- Verify a coding-agent branch before merge with `skylos done --base main` (test runner + deleted/skipped/rigged test detection + `.skylos/receipts/latest.json`) and deterministic `skylos verify --diff`.
- Install real-time agent hooks (`skylos agent install-hooks`) to guard Claude Code, Codex, or Cursor edits, secret reads, package installs, and `--no-verify` bypasses.
- Inventory LLM/agent integrations (`skylos discover .`) and score static OWASP LLM/Agentic guardrails (`skylos defend .`).
- Set up diff-scoped, local-only CI pull-request gates (`skylos cicd init --no-upload`, `skylos cicd gate`, GitHub `action.yml`, `.pre-commit-hooks.yaml`).
- **Sibling Routing**:
  - Dynamic LLM prompt red-teaming, jailbreak/PII evals, and model comparison: `promptfoo`
  - Multi-phase isolated-agent deep vulnerability discovery audits with attack paths: `security-audit-skill`
  - Single-binary 100% Rust SAST and `.claude-plugin`/system-prompt audit: `safe-anything`
  - Human/subagent two-axis Standards + Spec PR code review: `code-review` (or `open-code-review`)
  - Read-only CVE/KEV/EPSS/SSVC threat-intelligence MCP lookups: `cve-mcp-server`
  - Agent/MCP server security scanning via Snyk: `snyk-agent-scan`
  - Authorized external bug-bounty or red-team engagements: `claude-bughunter`
  - Formal proofs and Proof-Driven Development (Lean/Verus/TLA+): `pdd-kit` / `rattle`
  - Writing unit tests or TDD workflows: `tdd` / `testing-strategies`

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/skylos` (on macOS use `/private/tmp` rather than symlinked `/tmp`) to verify the 12 pinned SHA-256 digests in `references/source.json`. Tool discovery is offline and sets `runtime_verified: false`.

2. **Select the narrowest Skylos workflow** (requires `pip install skylos`, Python `>=3.11`, no account or LLM needed for core checks):
   - **Local / diff scan**: `skylos . -a` or `skylos . -a --diff origin/main --gate` (`--format rich|pretty|json|json-ci|llm|concise|report-md|report-html`, `--sarif`, `--tui`).
   - **Coding-agent done gate**: `skylos done --base main` (auto-runs `pytest`; other runners need `[tool.skylos.done] test_command`). Use `skylos verify --diff origin/main` for fast static AI-code + `HIGH`/`CRITICAL` security/secret + local API proof (no LLM).
   - **Real-time hooks**: `skylos agent install-hooks` (Claude Code), `--codex`, or `--cursor`; inspect blocked actions with `skylos agent recap`.
   - **AI-app static defense**: `skylos discover .` and `skylos defend . --fail-on critical` (13 AST checks, SHA-256 attestation digest).
   - **CI PR gate**: `skylos cicd init --no-upload` (supports GitHub Actions, GitLab, Jenkins, Bitbucket, Azure, CircleCI, or `--ci other`).

3. **Configure conventions and suppressions cleanly**:
   - Config precedence per directory: `.skylos.toml` > `skylos.toml` > `pyproject.toml` (`[tool.skylos]`), inheriting upward unless `root = true`.
   - Fix bursts of dead-code false positives with `skylos whitelist --suggest .`, `[[dead_code.entrypoints]]` / `entrypoint_paths` / `entrypoint_modules`, or `[overrides."glob/**"]` (with `reason`). Avoid broad `app` whitelists.
   - Adopt on legacy repos via `skylos baseline .` + `--baseline` or `--diff origin/main`. Use inline `# skylos: ignore[SKY-XXXX] <reason>` only for single justified lines.

4. **Check language-depth, egress, and MCP auth boundaries**:
   - Python is deepest; TS/JS and Java follow. Rust dead code is experimental (`--confidence 40`); C++ is narrow file-local; Shell has no dead-code engine.
   - `skylos verify` local/workspace API proof covers **Python, TS/JS, Go, and Java only**; other languages return `incomplete` (exit `2`).
   - `skylos done` test-tampering inventory covers **Python and JS/TS** (full) and **Go** (deletions are advice); other languages report `NOT RUN` (non-blocking) and rely on JUnit base reruns.
   - Disable PyPI upgrade notices with `SKYLOS_NO_TELEMETRY=1`, registry hallucination lookups with `skylos verify --no-dependency-hallucinations` (or `unknown_imports = "off"`), and Cloud custom-rule sync when a token is present with `SKYLOS_CUSTOM_RULES='[]'`.
   - **MCP auth nuance**: local CLI needs no key. In `skylos mcp`, without `SKYLOS_API_KEY`, only `analyze` (5 calls/day) and the 8 local graph/change-map tools work; all other MCP tools require `SKYLOS_API_KEY`. Network transports (`sse`, `streamable-http`) require `SKYLOS_MCP_TOKEN` (`>=16` chars).

5. **Gate mutating, execution, and outbound operations with explicit user confirmation**:
   - Confirm before running `skylos clean --apply`, `skylos agent install-hooks`, `skylos agent harden --write`, `skylos cloud` / `--upload`, `skylos ingest claude-security` (uploads by default unless `--no-upload`), `--allow-coverage-execution`, or optional `skylos[llm]` / `TYPESAFE_API_KEY` calls.

## Examples

- **Local full check on changed lines and generate a local-only PR gate**:
  ```bash
  skylos . -a --diff origin/main --gate
  skylos cicd init --no-upload
  ```
- **Verify an agent branch with non-pytest tests (`skylos.toml`)**:
  ```toml
  [done]
  test_command = "npm test"

  [gate]
  fail_on_critical = true
  max_security = 0
  max_quality = 10
  ```
  ```bash
  skylos done --base main
  skylos verify --diff origin/main --no-dependency-hallucinations
  ```

## Best practices

- Never treat exit code `2` as clean: it means incomplete analysis or unsupported proof coverage (main scan, `verify`, `done`, `cicd gate`).
- Keep the three `verify` commands distinct: `skylos verify` (no-LLM static verifier), `skylos agent verify` (LLM/Jev dead-code review), and `skylos . --verify` (Skylos Cloud prover).
- Keep `[tool.skylos.done]` and `[tool.skylos.gate]` committed on the base branch so `SKYLOS_POLICY_BASE` prevents PRs from loosening their own checks.
- Pin `skylos[dart]` only when a C compiler is available (no wheels) and `skylos[postgres]` when scanning `.sql` files (`--quality --danger`).

## References

- [references/upstream.md](references/upstream.md) — verified 8-group CLI surface, 14-language matrix, config keys, network/MCP auth, and exit codes.
- [references/source.json](references/source.json) — pinned `v5.14.0` commit `8cbb86e0b57f28d9bc816b64a18d501089c6f01c`, `Apache-2.0`, and 12 SHA-256 digests.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — 6 authored routing, guardrail, config, language-depth, and privacy/MCP eval scenarios.
