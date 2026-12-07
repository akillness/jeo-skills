# Upstream Provenance: `sidharthrajaram/walle`

- **Repository**: <https://github.com/sidharthrajaram/walle>
- **Pinned Commit**: `d712dafd46adfdeaf2d13bc8d9a8c9a54b332339` (`2026-12-04`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/sidharthrajaram/walle.git` (Swift 5.10 `Package.swift` for `walle` CLI + `WalleBar`)
- Upstream installer (macOS 13+, review before running): `curl -fsSL https://raw.githubusercontent.com/sidharthrajaram/walle/main/install.sh | bash`
- Uninstall: `curl -fsSL https://raw.githubusercontent.com/sidharthrajaram/walle/main/install.sh | bash -s -- --uninstall`
- Supported runtimes/tools: swift, git

## Key Architecture & Concepts

- **Local-Only Agent Inspection**: Uses the user's own local Claude Code or Codex account with no external cloud upload.
- **Interactive Review & Safety Checks**: `walle review` walks one item at a time (`c` clean / `n` skip) and avoids files in use, recently modified, or containing unpushed git work.
- **Persistent Keep/Skip Memory**: `walle note "..."` and `walle note --file <path>` preserve retention preferences across future scans.
- **Menu Bar Watcher (`WalleBar`)**: Polls every 10 minutes on macOS 13+ to surface reclaimable GB and recurring exhaust sources.
- **Safe Operation**: Verified offline preflight validation (`scripts/preflight.py --json`) with SHA-256 file integrity digests; no upstream code is vendored.
- **Boundaries**: Gate remote installer scripts (`curl ... install.sh | bash`), file deletions during `walle review`, and menu bar app installations (`~/Applications`) with explicit user confirmation. Never auto-delete unpushed git changes or active worktrees.
