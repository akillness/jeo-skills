# Upstream Provenance: `vercel-labs/agent-desktop`

- **Repository**: <https://github.com/vercel-labs/agent-desktop>
- **Pinned Commit**: `5cea3a7d4a06193191602e34b11f61e2d70ddbd6` (`2026-12-17`)
- **License**: `Apache-2.0`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Repository: `git clone https://github.com/vercel-labs/agent-desktop.git`
- npm package: `agent-desktop` (`npm install -g agent-desktop` / `npx agent-desktop`)
- Native build & docs: Rust workspace (`Cargo.toml`, `crates/`), C library, `CONCEPTS.md`, `skills/`

## Key Architecture & Concepts

- **Accessibility-Tree Computer Use**: Reads native macOS/Windows/Linux accessibility trees into structured JSON with actionable refs, avoiding brittle pixel coordinates.
- **Model-Agnostic Loop**: Ships as a standalone CLI + C library with no embedded model; the calling agent inspects refs, clicks/types, and re-snapshots.
- **Desktop Privacy Boundary**: Snapshots and clipboard reads may expose private windows or secrets; keep all artifacts local and redacted.
- **Boundaries**: Route web browser automation to `aside-browser` or `agent-browser`, and coding-agent terminal orchestration to `herdr`.
