---
name: rustyard
description: >
  Operate rustyardorg/rustyard (MIT), the free open-source Rust app store and package manager (native Iced GPU GUI + CLI, checksum-verified user-account installs, zero telemetry) for discovering, installing, updating, and swapping Rust alternatives (rustyard search, install, update --all, oxidize, replace/restore, uninstall), paired with a local stdio MCP server (rustyard mcp), a read-only remote Streamable HTTP MCP server (https://api.rustyard.store/mcp), and a keyless open REST API (rustyard.store/api/v1/apps.json). Use when finding Rust replacements for existing tools, operating rustyard CLI/MCP, or querying the Rustyard registry. Do not use for porting/rewriting an existing codebase into Rust (route to rust-anything) or general OS package/service setup outside Rust alternatives (route to system-environment-setup). Triggers on: rustyard, rust app store, rust alternatives package manager, rustyard mcp, rustyard oxidize.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream ships native binaries for macOS 11+, Windows 10/11, Linux (Debian/Ubuntu/Fedora/Arch/Nix), source builds on Rust >=1.88, and a keyless remote MCP at https://api.rustyard.store/mcp.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/rustyardorg/rustyard
  upstream_commit: bf5ece83fca9c08459dec9739e25356d92cedba3
  pinned_at: "2026-12-19"
---
# Rustyard (`rustyardorg/rustyard`)

Source-pinned operator guide for `rustyardorg/rustyard` (`MIT`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate rustyardorg/rustyard (MIT), the free open-source Rust app store and package manager (native Iced GPU GUI + CLI, checksum-verified user-account installs, zero telemetry) for discovering, installing, updating, and swapping Rust alternatives (rustyard search, install, update --all, oxidize, replace/restore, uninstall), paired with a local stdio MCP server (rustyard mcp), a read-only remote Streamable HTTP MCP server (https://api.rustyard.store/mcp), and a keyless open REST API (rustyard.store/api/v1/apps.json). Use when finding Rust replacements for existing tools, operating rustyard CLI/MCP, or querying the Rustyard registry. Do not use for porting/rewriting an existing codebase into Rust (route to rust-anything) or general OS package/service setup outside Rust alternatives (route to system-environment-setup). Triggers on: rustyard, rust app store, rust alternatives package manager, rustyard mcp, rustyard oxidize.
- **License & Boundary**: `MIT` (Rust Foundation logo in upstream `crates/rustyard/assets/` is CC-BY-4.0); keep zero upstream binaries or artwork vendored in `jeo-skills`. Prefer read-only discovery (`search`, `oxidize`, remote MCP/REST API) before mutating installs, confirm before `rustyard replace <app>` overrides standard commands, and gate installers, MCP config edits, and install/update/uninstall actions with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Start with read-only discovery (`rustyard search <tool>`, `rustyard oxidize`, `https://api.rustyard.store/mcp`, or `https://rustyard.store/api/v1/apps.json`) to check replacement fidelity and caveats**
3. **Choose the narrowest install channel (Homebrew cask/CLI, verified release binary, Nix, or `cargo install --locked`) and keep zero upstream binaries or CC-BY-4.0 Rust Foundation artwork vendored**
4. **Before registering `rustyard mcp` (stdio, write-capable with approval) vs `https://api.rustyard.store/mcp` (Streamable HTTP, read-only), confirm the host client config change (`claude mcp add` or `~/.codex/config.toml`)**
5. **Warn before running `rustyard replace <app>` because it redirects standard shell commands (e.g., `ls` -> `eza`); document rollback via `rustyard restore <app>`**
6. **Gate Homebrew/curl-pipe/PowerShell/Cargo installs, MCP client config edits, and `rustyard install`/`update`/`uninstall` actions with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
