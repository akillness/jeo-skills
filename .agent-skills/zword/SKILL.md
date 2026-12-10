---
name: zword
description: >
  Operate sai2fast/zword, a pure-Rust (Apache-2.0, Rust 1.98+, ~60 MB memory, no JVM/Python) binary reverse engineering engine shipping the zword CLI and multi-agent zword-mcp server. Decompiles ELF, PE, Mach-O, firmware, IPSW, kernelcache, dyld shared cache, APK, and IPA targets into typed C pseudocode backed by original bytes and confidence status (complete/partial). Use when inspecting binaries via zword, registering zword-mcp (previewing with zword-mcp setup --print), or calling find_function, function_at, decompile, callers, caller_args, find_string, or metadata. Do not use for clean-room JS/Electron/app rebuilding (route to craft-anything or rea) or external web bug-bounty recon (route to claude-bughunter). Triggers on: zword, zword-mcp, rust decompiler mcp, decompile binary elf pe mach-o, firmware reverse engineering mcp.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream ships prebuilt archives (Linux/macOS/Windows x64/ARM64) or builds from source with Rust 1.98+.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/sai2fast/zword
  upstream_commit: a83dfd13db6481f69c0da2ee870b9228f9350122
  pinned_at: "2026-12-10"
---
# Zword (`sai2fast/zword`)

Source-pinned operator guide for `sai2fast/zword` (Apache-2.0), providing verified workflows for pure-Rust whole-binary decompilation, `zword-mcp` setup previews, authorized binary analysis boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate sai2fast/zword, a pure-Rust (Apache-2.0, Rust 1.98+, ~60 MB memory, no JVM/Python) binary reverse engineering engine shipping the zword CLI and multi-agent zword-mcp server. Decompiles ELF, PE, Mach-O, firmware, IPSW, kernelcache, dyld shared cache, APK, and IPA targets into typed C pseudocode backed by original bytes and confidence status (complete/partial). Use when inspecting binaries via zword, registering zword-mcp (previewing with zword-mcp setup --print), or calling find_function, function_at, decompile, callers, caller_args, find_string, or metadata. Do not use for clean-room JS/Electron/app rebuilding (route to craft-anything or rea) or external web bug-bounty recon (route to claude-bughunter). Triggers on: zword, zword-mcp, rust decompiler mcp, decompile binary elf pe mach-o, firmware reverse engineering mcp.
- Boundary: Inspect only authorized/owned binaries or samples inside an isolated workspace; never execute untrusted samples; always preview MCP client edits with `zword-mcp setup --print` before writing configs; gate prebuilt archive downloads, `cargo install --locked`, and MCP client registration with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Choose an approved installation channel and verify Rust 1.98+ if building from source:**
   - Prebuilt package: download and verify archive checksum from `sai2fast/zword` releases (`docs/install.md#prebuilt-binaries`)
   - Source build: `cargo install --locked --path . --bin zword --bin zword-mcp`
3. **Preview MCP client registration dry-run first (`zword-mcp setup --print`) before running `zword-mcp setup` or manual `claude mcp add zword -- /abs/path/zword-mcp --store /abs/path/zword-store --import-root /abs/path/samples`**
4. **Start with unfamiliar-file triage (`docs/quickstart.md#start-with-an-unfamiliar-file`) and keep untrusted samples confined to the dedicated `--import-root` sandbox**
5. **Query functions, cross-references, strings, and class metadata using `find_function`, `function_at`, `decompile`, `callers`, `caller_args`, `find_string`, and `metadata`, verifying `complete` vs `partial` status and cited original bytes**
6. **Gate archive downloads, Cargo builds, MCP client config writes, and sample imports with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
