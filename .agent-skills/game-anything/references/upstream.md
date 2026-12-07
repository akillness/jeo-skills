# Upstream Provenance: `HKUDS/Game-Anything`

- **Repository**: <https://github.com/HKUDS/Game-Anything>
- **Pinned Commit**: `61b25df648cae1029d3f5d449dd5be3c3eee578e` (`2026-12-07`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/HKUDS/Game-Anything.git game-anything`
- CLI bootstrap: `npm install && node harness/cli/ga.mjs --help`
- Workspace integration scripts: `bash scripts/install.sh <workspace> --claude` (also supports `--codex`, `--gemini`, `--workbuddy`)
- Supported runtimes/tools: node, npm, python3

## Key Architecture & Concepts

- **Shared Rules, Seeds, and Rewards**: Players and AI agents interact with identical deterministic game environments via `harness/agent-api/` (JS and Python adapters).
- **Genre Templates and Style Packs**: Reusable scaffolds under `harness/kits/genre-templates`, `style-packs`, and `engine-templates` paired with six-check validation (`verify-games.mjs`).
- **GameHub & AGX Platform**: Offline and web showcase (`gamehub/`) for playing, evaluating, and contributing learning games via PRs.
- **Safe Operation**: Verify source manifest offline via `scripts/preflight.py --json` before running workspace installers or npm builds.
- **Safe Operation**: Verified offline preflight validation (`scripts/preflight.py --json`) with SHA-256 file integrity digests; no upstream code is vendored.
- **Boundaries**: Gate npm installs, workspace installer scripts (`scripts/install.sh`), game server launches, and GameHub PR submissions with explicit user confirmation.
