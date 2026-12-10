---
name: playwright
description: >
  Operate microsoft/playwright (Apache-2.0) for cross-browser Chromium, Firefox, and WebKit automation, web-game playtesting (detecting canvas hangs, console/pageerror failures, and broken HUDs), Playwright Test, @playwright/cli, and Playwright MCP (@playwright/mcp). Use when initializing npm init playwright@latest, running npx playwright test, wiring npx @playwright/mcp@latest, or scripting headless game playtests. Do not use for reusing an already-open logged-in Chrome tab (route to playwriter) or clean CDP-harness recipes (route to browser-harness). Triggers on: playwright, microsoft/playwright, @playwright/mcp, @playwright/cli, playwright test, browser game playtest.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream runs on Node.js with Chromium, Firefox, and WebKit browser binaries.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/microsoft/playwright
  upstream_commit: 1ae6ed1bd1fd83d54a8b39f1b9a37447871f91a2
  pinned_at: "2026-12-10"
---
# Playwright (`microsoft/playwright`)

Source-pinned operator guide for `microsoft/playwright` (Apache-2.0), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate microsoft/playwright (Apache-2.0) for cross-browser Chromium, Firefox, and WebKit automation, web-game playtesting (detecting canvas hangs, console/pageerror failures, and broken HUDs), Playwright Test, @playwright/cli, and Playwright MCP (@playwright/mcp). Use when initializing npm init playwright@latest, running npx playwright test, wiring npx @playwright/mcp@latest, or scripting headless game playtests. Do not use for reusing an already-open logged-in Chrome tab (route to playwriter) or clean CDP-harness recipes (route to browser-harness). Triggers on: playwright, microsoft/playwright, @playwright/mcp, @playwright/cli, playwright test, browser game playtest.
- Boundary: Gate browser binary downloads (`npx playwright install`), global CLI installs (`npm i -g @playwright/cli@latest`), MCP server registration, and navigation to live external URLs with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Check Node.js, `npm`, and `npx` availability before initializing tests or installing browser binaries**
3. **Choose the right entrypoint for the task (`npm init playwright@latest` + `npx playwright test`, `npm i -g @playwright/cli@latest`, or `npx @playwright/mcp@latest`)**
4. **Attach `pageerror`/`console` listeners and frame/canvas/HUD assertions when automating browser game playtests**
5. **Download browser binaries only when missing and approved (`npx playwright install chromium` for lightweight game playtests)**
6. **Gate browser downloads, global CLI installs, MCP config edits, and external site automation with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
