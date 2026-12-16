---
name: chrome-devtools-mcp
description: >
  Operate ChromeDevTools/chrome-devtools-mcp (v1.16.0, BSD-3-Clause), the official Chrome DevTools MCP server, standalone chrome-devtools CLI, multi-client plugin, and 8 bundled debugging skills (chrome-devtools, chrome-devtools-cli, a11y-debugging, cookie-debugging, debug-optimize-lcp, inspect-in-devtools, memory-leak-debugging, troubleshooting) for live Chrome DOM, console, network, Android, Lighthouse, and performance trace inspection. Use when configuring chrome-devtools-mcp flags (--browserUrl, --autoConnect, --headless, --isolated, --slim, --no-usage-statistics, --no-performance-crux), running chrome-devtools CLI commands, or installing official Chrome DevTools agent plugins/skills. Do not use on local macOS when Aside browser priority applies first (route to aside-browser) or for full Playwright test suites (route to playwright-cli). Triggers on: chrome-devtools-mcp, chrome-devtools cli, devtools trace, --autoConnect, --browserUrl, lighthouse_audit, debug-optimize-lcp, memory-leak-debugging.
allowed-tools: Read Glob Grep Bash
compatibility: Node.js LTS and current stable Google Chrome / Chrome for Testing (plus Android USB debugging via docs/debugging-android.md). Preflight runs offline in Python 3.10+.
license: BSD-3-Clause
metadata:
  version: "1.16.0"
  source: https://github.com/ChromeDevTools/chrome-devtools-mcp
  upstream_commit: 57eb74e3c917bbd9965a556230a962f35d92e49a
  pinned_at: "2026-12-16"
---

# Chrome DevTools MCP (`ChromeDevTools/chrome-devtools-mcp`)

Source-pinned operator guide for `ChromeDevTools/chrome-devtools-mcp` (`v1.16.0`, `BSD-3-Clause`, read-only mirror of Chromium `devtools-frontend/for_agents/`), providing the MCP server (`chrome-devtools-mcp`), standalone daemon CLI (`chrome-devtools`), multi-client plugins, and 8 official debugging skills.

## When to use this skill

- Wiring `npx -y chrome-devtools-mcp@latest` into an agent host (Antigravity, Claude Code, Codex, Cursor, VS Code/Copilot, Gemini CLI) with explicit privacy and isolation flags.
- Running standalone `chrome-devtools` CLI sessions (`chrome-devtools navigate_page`, `take_screenshot`, `stop`) without keeping all MCP tool schemas loaded in context.
- Installing or updating the 8 official upstream skills (`chrome-devtools`, `chrome-devtools-cli`, `a11y-debugging`, `cookie-debugging`, `debug-optimize-lcp`, `inspect-in-devtools`, `memory-leak-debugging`, `troubleshooting`) via native plugin marketplaces or manual copy from the global npm package.
- Capturing live Chrome console logs, network waterfalls, accessibility snapshots (`take_snapshot`), cookie/auth diagnostics, heap/memory leak analysis, Android target debugging, Lighthouse audits, and CPU/LCP traces (`performance_start_trace` -> `performance_stop_trace` -> `performance_analyze_insight`).
- Routing out: follow local browser priority (`aside-browser` first on macOS, then `moli`, `browser-use`, `browser-harness`, `playwriter`), and route multi-file Playwright test suites to `playwright-cli`.

## Instructions

1. **Run offline preflight first** to inspect `node`, `npx`, and installed Chrome DevTools binaries:
   ```bash
   python3 scripts/preflight.py --json
   ```

2. **Choose MCP server, standalone CLI, or official plugin mode deliberately**:
   - **MCP server**: `npx -y chrome-devtools-mcp@latest` (use `--slim` per `docs/slim-tool-reference.md` for a minimal tool surface when token budget is tight).
   - **Standalone CLI**: install globally (`npm i chrome-devtools-mcp@latest -g` with user confirmation) and run `chrome-devtools navigate_page 1 --url "..."` / `take_screenshot` / `stop`.
   - **Official plugin & 8 bundled skills**: use host-native plugin install (`ChromeDevTools/chrome-devtools-mcp`) or keep manually copied skills in sync whenever the npm package updates.
   - Limit tool categories via `--categoryEmulation=false`, `--categoryPerformance`, `--categoryNetwork` as documented in `docs/configuration.md`.

3. **Enforce profile, privacy, telemetry, and update-check flags**:
   - Default to isolated ephemeral profiles (`--isolated` or `--headless --isolated`) when automating untrusted sites.
   - **Never** attach `--autoConnect` (Chrome 144+ remote debugging) or `--browserUrl` / `--wsEndpoint` to a personal Chrome profile holding active bank/production/OAuth cookies unless the user explicitly approves attaching to that live session.
   - Disable usage statistics, CrUX field-data lookups, and npm update checks in private/regulated audits:
     `--no-usage-statistics --no-performance-crux` (or env `CHROME_DEVTOOLS_MCP_NO_USAGE_STATISTICS=1`, `CHROME_DEVTOOLS_MCP_NO_UPDATE_CHECKS=1`).
   - Never pass `--no-sandbox` or `--accept-insecure-certs` without explicit risk sign-off, and gate global npm installs, plugin marketplace writes, and Android ADB connections with explicit user confirmation.

4. **Run targeted diagnostics and clean up**:
   - Prefer `take_snapshot` (accessibility tree with UIDs) over raw full-page HTML dumps.
   - Pair `performance_start_trace(reload=true, autoStop=true)` with `performance_analyze_insight` for LCP and rendering investigations, and consult `docs/debugging-android.md` for mobile Chrome targets.
   - Stop background `chrome-devtools` sessions (`chrome-devtools stop`) when diagnostics complete.

## Examples

- **Privacy-hardened headless MCP config**:
  `npx -y chrome-devtools-mcp@latest --headless --isolated --no-usage-statistics --no-performance-crux`
- **Attach to an explicit local debug port for a dev app**:
  Start dev Chrome with `--remote-debugging-port=9222 --user-data-dir=/tmp/cdp-dev`, then run `npx -y chrome-devtools-mcp@latest --browser-url=http://127.0.0.1:9222`.
- **Standalone CLI capture and teardown**:
  Run `chrome-devtools navigate_page 1 --url "https://developers.chrome.com"`, `chrome-devtools take_screenshot 1 --filePath screenshot.png`, then `chrome-devtools stop`.

## Best practices

- Use `--slim` or disable unused `--category-*` flags when running alongside multiple other MCP servers.
- Always pair `--isolated` with temporary directories when testing untrusted external pages.
- Keep upstream skills version-matched to the installed `chrome-devtools-mcp` package so tool names and parameters never drift.
- Respect local browser routing priority (`aside-browser` > `moli` > `browser-use` > `browser-harness` > `playwriter`) unless the user explicitly requests DevTools MCP traces, network waterfalls, memory leak debugging, or Lighthouse audits.

## References

- Pinned upstream CLI, flags, 8 official skills, and tool categories: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
