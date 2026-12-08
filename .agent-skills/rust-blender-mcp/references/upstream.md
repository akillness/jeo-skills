# Upstream Provenance: `EL4CTEO/rust-blender-mcp`

- **Repository**: <https://github.com/EL4CTEO/rust-blender-mcp>
- **Pinned Commit**: `9feab48b0562fda7ccab701a8498ae91c248ac11` (`2026-12-07`)
- **License**: `Apache-2.0`
- **Primary Interface**: `mcp`

## Installation & Setup Channels

- npm global package: `npm install -g @el4cteo/rust-blender-mcp`
- Rust crate: `cargo install rust-blender-mcp`
- Blender 4.2+ extension wiring & diagnostics: `rust-blender-mcp install` and `rust-blender-mcp doctor`
- MCP registration: `claude mcp add --scope user blender -- rust-blender-mcp` (or `{"mcpServers": {"blender": {"command": "rust-blender-mcp"}}}`)

## Key Architecture & Concepts

- **21 Typed Tools + Transactional `batch`**: Covers scene inspection (`scene`, `inspect`, `look`, `measure`), modeling (`object`, `modifier`, `mesh_edit`, `set`), shading/assets (`material`, `nodes`, `uv`, `bake`, `assets`), animation/rendering (`animate`, `stage`, `render`), session/file control (`file`, `undo`, `session`), and guarded `exec`/`batch` (up to 200 ops in one undo step with rollback on error), plus 4 prompts and 3 `blender://` resources.
- **Safety Flags**: `--exec off|guarded|full` (`BMCP_EXEC`, default `guarded`), `--read-only` (`BMCP_READ_ONLY`), `--factory-startup` (`BMCP_FACTORY_STARTUP`), `--blender`, `--pid`, and loopback-only `--connect` / `--token` (`BMCP_TCP_LISTEN=127.0.0.1:<port>` over SSH tunnel, since TCP tokens travel unencrypted).
- **Build & Test**: `cargo build --release`, `cargo test`, `cargo test --release -p rust-blender-mcp --test e2e -- --ignored` (requires Blender).
- **Boundaries**: Never substitute zero-code Windows binary lures such as `liebridunin1973/meshmuse` for verified Blender MCP bridges. Route zero-Blender headless CAD modeling to `sculta`.
