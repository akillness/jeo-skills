# Upstream Provenance: `ZSeven-W/dsh-game-studio`

- **Repository**: <https://github.com/ZSeven-W/dsh-game-studio>
- **Pinned Commit**: `0b830dd81cfede23b9299e732d1f7e525ab8f94e` (`2026-12-04`)
- **License**: `MIT`
- **Primary Interface**: `mcp`

## Installation & Setup Channels

- Package: `@zseven-w/dsh-game-studio` (see `INSTALL.md` for DSH / Codex / Claude / Antigravity setup)
- Source repository: `git clone https://github.com/ZSeven-W/dsh-game-studio.git`
- Playable wall & templates: `2D` top-down & `3D` voxel Three.js templates

## Key Architecture & Concepts

- **16 MCP Game Tools**: Covers generation, cost-checked AI art (`game_studio_generate_asset`), headless Chrome/Edge playtests (`game_studio_playtest`), version rollback, HTML/`<4 MB` WeChat Mini Game export, Cloudflare Quick Tunnels, and GitHub Pages publishing.
- **Deterministic Autoplay & Cost Guard**: Uses `window.__autoplay` for grid/card/rhythm playtests and surfaces an approval card before spending OpenAI/Codex art tokens.
- **Boundaries**: Route full Electron multi-engine studio apps to `ohmygame` and AGX learning games to `game-anything`; gate installs, art spend, tunnels, and public publishes with user confirmation.
