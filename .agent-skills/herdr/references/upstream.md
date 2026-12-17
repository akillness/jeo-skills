# Upstream Provenance: `herdrdev/herdr`

- **Repository**: <https://github.com/herdrdev/herdr>
- **Pinned Commit**: `fc0f99a5c54e40e60270c4f91c20ebaef03bb924` (`2026-12-17`)
- **License**: `Apache-2.0`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Repository: `git clone https://github.com/herdrdev/herdr.git`
- Install channels: `brew install herdr`, `mise use -g herdr`, GitHub Releases binaries, or user-approved `curl -fsSL https://herdr.dev/install.sh | sh`
- Interfaces: `herdr` TUI/daemon, CLI & socket API (`herdr.dev/docs/socket-api/`), upstream `skills/`, and plugins marketplace

## Key Architecture & Concepts

- **Single-Binary Rust Agent Runtime**: Owns agent terminals without wrapping or replacing Claude Code, Codex, Cursor, OpenCode, or Grok, with zero Electron overhead.
- **Working / Blocked / Idle State Tracking**: Flags blocked panes immediately so operators and peer agents never hunt for stuck sessions.
- **Detachable Local + SSH Multi-Machine View**: Keeps terminals alive in a background server across client closes or SSH drops and restores layouts/resumable sessions after reboots.
- **Boundaries**: Route Electron chat-room AI bot teams to `openmausbot`, OpenRig rig daemons to `openrig`, and worktree review boards to `orca`.
