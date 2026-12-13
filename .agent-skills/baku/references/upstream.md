# Upstream Provenance: `anomalyco/baku`

- **Repository**: <https://github.com/anomalyco/baku>
- **Pinned Commit**: `d067d1429c4ec4672171aa7a386afae710a8c881` (`2026-12-13`)
- **License**: `GPL-3.0-or-later`
- **Primary Interface**: `hybrid`

## Installation & Setup Channels

- Repository: `git clone https://github.com/anomalyco/baku.git`
- Signed release archives (`v0.5.1`): `baku-*-darwin-arm64.tar.xz`, `baku-*-linux-x64.tar.zst`, `SHA256SUMS`, `SHA256SUMS.sshsig`
- CLI & MCP: `ba` CLI + MCP server `"baku"` (with `BAKU_RUNTIME_DIR=/tmp/baku` sandbox option)

## Key Architecture & Concepts

- **Warm Headless Blender 5.3 Daemon**: Eliminates cold-start latency while keeping Blender 5.3 completely headless (`libbaku.so`).
- **Confined Psychoscript & Rollback**: Agents author scene transformations in JavaScript rather than arbitrary Python, backed by exact scene snapshots.
- **GPL-3.0-or-later Boundary**: Linked in-process against Blender; keep zero upstream Rust/JS source or binaries vendored in jeo-skills.
- **Boundaries**: Route GUI Blender MCP editing to `blender-mcp` / `rust-blender-mcp`, photo-to-bpy Cycles code rebuilds to `unrender`, and pure-Rust CAD to `sculta`.
