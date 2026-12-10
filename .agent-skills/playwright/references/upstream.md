# Upstream Provenance: `microsoft/playwright`

- **Repository**: <https://github.com/microsoft/playwright>
- **Pinned Commit**: `1ae6ed1bd1fd83d54a8b39f1b9a37447871f91a2` (`2026-12-10`)
- **License**: `Apache-2.0`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Playwright Test: `npm init playwright@latest` then `npx playwright test`
- Playwright CLI: `npm i -g @playwright/cli@latest`
- Playwright MCP: `npx @playwright/mcp@latest`

## Key Architecture & Concepts

- **Cross-Engine Browser Automation**: Drives Chromium, Firefox, and WebKit reliably with auto-waiting, trace viewer, and `console`/`pageerror` capture for web apps and HTML5/WebGL games.
- **Four Entrypoints**: Playwright Test (`npx playwright test`), `@playwright/cli`, `@playwright/mcp`, and programmatic Node library (`npm i playwright`).
- **Boundaries**: Route existing-session Chrome reuse to `playwriter` and clean CDP-only recipes to `browser-harness`; gate installs, downloads, and live runs with user confirmation.
