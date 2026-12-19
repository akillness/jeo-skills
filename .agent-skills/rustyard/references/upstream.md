# Rustyard Upstream Reference

- **Repository**: <https://github.com/rustyardorg/rustyard>
- **Pinned Commit**: `bf5ece83fca9c08459dec9739e25356d92cedba3` (`2026-12-19`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- macOS GUI / CLI via Homebrew: `brew install --cask rustyardorg/tap/rustyard` or `brew install rustyardorg/tap/rustyard-cli`
- CLI script (inspect first): `curl -fsSL https://rustyard.store/install.sh | sh` (Windows: `irm https://rustyard.store/install.ps1 | iex`)
- From source (Rust `>=1.88`): `cargo install --git https://github.com/rustyardorg/rustyard --locked rustyard`
- Remote read-only MCP: `https://api.rustyard.store/mcp` (`io.github.rustyardorg/rustyard`); REST API: `https://rustyard.store/api/v1/apps.json`

## Key Architecture & Concepts

- **Checksum-Verified User-Account Installs**: Native Iced GPU GUI + CLI, no account or telemetry, verifies download SHA-256 checksums, refuses unverified downloads or admin-only installers in MCP mode.
- **Discovery & Replacement**: `rustyard search`, `rustyard oxidize` (scans installed tools with Rust alternatives), `rustyard replace <app>` / `rustyard restore <app>`.
- **Dual MCP Servers**: Local stdio `rustyard mcp` (read + approval-gated `install`/`update`/`uninstall`) and keyless remote Streamable HTTP `https://api.rustyard.store/mcp` (read-only `search_apps`, `get_app`, `find_alternatives`, `list_categories`).
- **Boundaries**: Route rewriting/porting existing source code into Rust to `rust-anything`, and general OS package/service provisioning to `system-environment-setup`.
