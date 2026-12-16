# Upstream Provenance: `ChromeDevTools/chrome-devtools-mcp`

- **Repository**: <https://github.com/ChromeDevTools/chrome-devtools-mcp> (read-only mirror of Chromium `devtools-frontend/for_agents/`)
- **Pinned Commit**: `57eb74e3c917bbd9965a556230a962f35d92e49a` (`v1.16.0`, `2026-12-16`)
- **License**: `BSD-3-Clause`
- **Binaries (`package.json`)**: `chrome-devtools-mcp` (MCP server) and `chrome-devtools` (standalone CLI)

## Bundled Official Skills (`skills/`)

- `chrome-devtools` — Debug and automate pages with the MCP tools
- `chrome-devtools-cli` — Run the standalone `chrome-devtools` CLI and write shell scripts with it (requires global install)
- `a11y-debugging` — Audit and fix accessibility issues
- `cookie-debugging` — Debug cookies, sessions, and authentication
- `debug-optimize-lcp` — Debug and improve Largest Contentful Paint
- `inspect-in-devtools` — Inspect targets and address comments in DevTools
- `memory-leak-debugging` — Find and fix memory leaks
- `troubleshooting` — Fix connection problems between MCP and Chrome

## Plugin & Installation Channels

- **MCP server (npx)**: `npx -y chrome-devtools-mcp@latest`
- **Global CLI + skills**: `npm i chrome-devtools-mcp@latest -g` (ships `skills/` inside the npm package)
- **Native plugins**: Claude Code (`/plugin marketplace add ChromeDevTools/chrome-devtools-mcp` -> `/plugin install chrome-devtools-mcp@chrome-devtools-plugins`), Codex (`codex plugin marketplace add ChromeDevTools/chrome-devtools-mcp`), Copilot / VS Code (`Chat: Install Plugin From Source`), Cursor (`.cursor-plugin`), Kimi Code (`.kimi-code-plugin`), Gemini CLI (`gemini extensions install --auto-update https://github.com/ChromeDevTools/chrome-devtools-mcp`)

## Key CLI, Configuration Flags & Environment Variables (`docs/configuration.md`, `docs/cli.md`, `docs/slim-tool-reference.md`, `docs/debugging-android.md`)

- **Browser target**: `--channel stable|canary|beta|dev`, `--executablePath`, `--browserUrl` / `--browser-url`, `--wsEndpoint`, `--autoConnect` (Chrome 144+), Android remote debugging (`docs/debugging-android.md`)
- **Isolation & Headless**: `--headless`, `--isolated` (temp profile cleaned on close), `--userDataDir`
- **Context & Categories**: `--slim` (`docs/slim-tool-reference.md`), `--categoryEmulation`, `--categoryPerformance`, `--categoryNetwork`
- **Privacy & Security**: `--no-usage-statistics` (or `CHROME_DEVTOOLS_MCP_NO_USAGE_STATISTICS=1` / `CI=1`), `--no-performance-crux`, `CHROME_DEVTOOLS_MCP_NO_UPDATE_CHECKS=1`, `--acceptInsecureCerts` (danger: gated), `--chromeArg`

## Core Tool Categories (`docs/tool-reference.md`)

- **Input**: `click`, `fill`, `fill_form`, `hover`, `press_key`, `upload_file`, `drag`
- **Navigation**: `navigate_page`, `new_page`, `list_pages`, `select_page`, `close_page`, `wait_for`
- **Debugging**: `take_snapshot`, `take_screenshot`, `evaluate_script`, `list_console_messages`, `get_console_message`
- **Network**: `list_network_requests`, `get_network_request`
- **Performance & Audits**: `performance_start_trace`, `performance_stop_trace`, `performance_analyze_insight`, `lighthouse_audit`, `take_memory_snapshot`

## Boundaries & Cross-Routing

- **Safety**: Never attach `--autoConnect` or `--browserUrl` to a daily-driver browser holding sensitive personal/auth sessions without explicit user consent; keep zero upstream source vendored in `jeo-skills`.
- **Route out**:
  - Local macOS Aside priority -> `aside-browser`
  - Playwright E2E test suites -> `playwright-cli`
  - Lightweight headless DOM fetch -> `lightpanda` / `moli`
