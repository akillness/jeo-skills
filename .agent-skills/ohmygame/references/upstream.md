# Upstream Provenance: `WhiteTowerAI/ohmygame`

- **Repository**: <https://github.com/WhiteTowerAI/ohmygame>
- **Pinned Commit**: `12f7e671c7db48ec2e55f2d1d1e81435d21e82ed` (`2026-12-04`)
- **License**: `Apache-2.0`
- **Primary Interface**: `hybrid`

## Installation & Setup Channels

- Desktop installers (macOS Apple silicon / Windows x64): <https://github.com/WhiteTowerAI/ohmygame/releases>
- Source build: `git clone https://github.com/WhiteTowerAI/ohmygame.git && bun install --frozen-lockfile`
- Dev launch: `bun run dev` (web renderer + daemon) or `bun run dev:desktop` (Electron app)

## Key Architecture & Concepts

- **Unified Canvas + Coding Studio**: Keeps GDDs, images, video, 3D, voices, SFX, music, code, and live self-playtest side-by-side.
- **Open Extensibility**: Supports BYOK (no per-run markup), external MCP agents (`docs/external-agents.md`), custom Skills, and engine plugins.
- **Boundaries**: Route DeepSeek Harness sidebar templates to `dsh-game-studio` and publish-time Godot/Bevy/Babylon CLI generation to `godogen`; gate installs, BYOK spend, and publishes with user confirmation.
