# Upstream Provenance: `sai2fast/zword`

- **Repository**: <https://github.com/sai2fast/zword>
- **Pinned Commit**: `a83dfd13db6481f69c0da2ee870b9228f9350122` (`2026-12-09`)
- **License**: `Apache-2.0`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Prebuilt packages (Linux/macOS/Windows, x86-64/ARM64): verify archive checksum (`docs/install.md#prebuilt-binaries`), unpack `zword` + `zword-mcp`, and put on `PATH`
- Source build (Rust 1.98+): `cargo install --locked --path . --bin zword --bin zword-mcp`
- Client setup: `zword-mcp setup --print` (preview), then `zword-mcp setup` or `claude mcp add zword -- /abs/path/zword-mcp --store /abs/path/zword-store --import-root /abs/path/samples`

## Key Architecture & Concepts

- **Whole-Binary Pure-Rust Engine**: ~60 MB memory footprint without JVM or Python; parses ELF, PE, Mach-O, firmware, IPSW, kernelcache, dyld shared cache, APK, and IPA containers while preserving original byte coordinates.
- **Evidence-Backed MCP Tools**: Single-call `find_function`, `function_at`, `decompile`, `callers`, `caller_args`, `find_string`, and `metadata` returning paged typed C pseudocode with `complete`/`partial` status and cited instruction bytes.
- **Boundaries**: Analyze only authorized binaries in an isolated sandbox without executing targets; preview MCP edits via `--print`; route JS/Electron/app clean-room rebuilds to `craft-anything` or `rea`; gate downloads, Cargo builds, and MCP registration with explicit user confirmation.
