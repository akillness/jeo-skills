# Upstream Provenance: `vercel-labs/agent-browser`

- **Repository**: <https://github.com/vercel-labs/agent-browser>
- **Pinned Commit**: `d6336111ab1d60fc0db0dad31ab05731f973c47e` (`2026-12-17`)
- **License**: `Apache-2.0`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Repository: `git clone https://github.com/vercel-labs/agent-browser.git`
- CLI install: `npm install -g agent-browser && agent-browser install` (or `brew install agent-browser`, or zero-install `npx agent-browser open ...`)
- Version-matched skills: `agent-browser skills get core`, `agent-browser skills list`, `npx skills add vercel-labs/agent-browser`

## Key Architecture & Concepts

- **Ref-Based Shell Loop**: Native Rust CLI talking to a per-`--session` background CDP daemon (`open`, `snapshot -i`, `click @e1`, `get url`, `close`).
- **Multi-Engine & Cloud Backends**: Defaults to Chrome for Testing; supports `--cdp`/`--auto-connect`, `--engine` (Lightpanda, Obscura, Firefox), iOS Simulator Safari, and cloud providers (Browserbase, Browserless, Browser Use, Kernel, AgentCore).
- **Fail-Closed Interactions**: Clicks fail explicitly when elements are hidden, disabled, off-viewport, or covered by overlays/banners instead of silently succeeding.
- **Boundaries**: Respect `aside-browser` priority on local macOS, route Chrome DevTools performance/Lighthouse traces to `chrome-devtools-mcp`, and route native OS apps to `agent-desktop`.
