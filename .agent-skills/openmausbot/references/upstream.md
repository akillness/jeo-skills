# Upstream Provenance: `milind-soni/OpenMausBot`

- **Repository**: <https://github.com/milind-soni/OpenMausBot>
- **Pinned Commit**: `e8f40c36a8982ce40eb7bbd4d2621d98a1873a41` (`2026-12-17`)
- **License**: `Apache-2.0`
- **Primary Interface**: `hybrid`

## Installation & Setup Channels

- Repository: `git clone https://github.com/milind-soni/OpenMausBot.git`
- Desktop releases: signed/notarized macOS `.dmg` (Apple Silicon & Intel), Windows `.exe`, Ubuntu `.deb`/AppImage, Fedora `.rpm`
- Workspace & server: TypeScript/React 19/Electron (`pnpm-workspace.yaml`), `server/`, `connector/`, `companion/`, `compose.yaml`, `Dockerfile`

## Key Architecture & Concepts

- **Chat-Room AI Team**: Each sidebar contact is an independent local-first Claude or Codex agent with its own persona, model, connected apps, and isolated VM.
- **Human-in-the-Loop Approvals**: Users watch bots work in real time and approve high-impact actions before execution.
- **Security & Sponsor Hygiene**: Follow `SECURITY.md` for connector/VM isolation and keep sponsor services optional.
- **Boundaries**: Route multi-pane terminal coding agent runtimes to `herdr` and direct OS GUI clicking to `agent-desktop`.
