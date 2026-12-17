---
name: agent-browser
description: >
  Operate vercel-labs/agent-browser (Apache-2.0), Vercel Labs' native Rust browser automation CLI for AI agents that drives persistent daemon-backed browser sessions via compact accessibility-tree snapshots (`agent-browser snapshot -i` -> `@e1` refs), semantic locators, `--session` isolation, `--cdp` / `--auto-connect`, alternate engines (Chrome for Testing, Lightpanda, Obscura, Firefox, iOS Simulator), and version-matched built-in skills (`agent-browser skills get core`). Use when running shell-driven ref-based browser automation outside macOS Aside priority. Do not use ahead of `aside-browser` on macOS when the user's signed-in Aside browser is available, or for native OS desktop apps (route to agent-desktop). Triggers on: agent-browser, vercel agent browser, agent-browser snapshot, agent-browser skills get core, browser automation cli.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream is a native Rust CLI distributed via npm (`agent-browser`) and Homebrew driving Chrome for Testing, CDP, Lightpanda, Firefox, iOS Simulator, or cloud browsers.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/vercel-labs/agent-browser
  upstream_commit: d6336111ab1d60fc0db0dad31ab05731f973c47e
  pinned_at: "2026-12-17"
---
# Agent Browser (`vercel-labs/agent-browser`)

Source-pinned operator guide for `vercel-labs/agent-browser` (`Apache-2.0`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate vercel-labs/agent-browser (Apache-2.0), Vercel Labs' native Rust browser automation CLI for AI agents that drives persistent daemon-backed browser sessions via compact accessibility-tree snapshots (`agent-browser snapshot -i` -> `@e1` refs), semantic locators, `--session` isolation, `--cdp` / `--auto-connect`, alternate engines (Chrome for Testing, Lightpanda, Obscura, Firefox, iOS Simulator), and version-matched built-in skills (`agent-browser skills get core`). Use when running shell-driven ref-based browser automation outside macOS Aside priority. Do not use ahead of `aside-browser` on macOS when the user's signed-in Aside browser is available, or for native OS desktop apps (route to agent-desktop). Triggers on: agent-browser, vercel agent browser, agent-browser snapshot, agent-browser skills get core, browser automation cli.
- **License & Boundary**: `Apache-2.0`; keep zero upstream Rust/npm binaries or browser caches vendored in `jeo-skills`. Follow local browser routing priority (`aside-browser` first on macOS unless the user explicitly asks for `agent-browser`); never attach `--cdp` or `--auto-connect` to personal signed-in Chrome profiles without explicit consent, and gate installs (`npm install -g agent-browser`, `agent-browser install`) and live state-mutating clicks/submissions with user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Check whether `aside-browser` takes precedence on local macOS; use `agent-browser` when explicitly requested, in headless/CI/Linux shells, or when `--session` / `--engine` / CDP CLI loops are needed**
3. **Load version-matched CLI guidance directly from the installed binary (`agent-browser skills get core` / `agent-browser skills list`) instead of guessing flags**
4. **Follow the ref loop strictly: `agent-browser open <url>` -> `agent-browser snapshot -i` -> act on `@eN` refs -> re-snapshot after every navigation or DOM change -> `agent-browser close`**
5. **Use isolated `--session` profiles for untrusted sites; never pass `--cdp` or `--auto-connect` against a personal Chrome profile holding active auth/banking cookies without explicit user consent**
6. **Gate `npm install -g agent-browser`, `brew install agent-browser`, `agent-browser install` (Chrome for Testing download), cloud provider credentials, and state-changing form submissions with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
