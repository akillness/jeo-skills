---
name: baku
description: >
  Operate anomalyco/baku (GPL-3.0-or-later), an agent-first headless Blender 5.3 warm daemon, `ba` CLI, and MCP server exposing the bpy API in confined JavaScript (Psychoscript) with exact rollback and snapshots on macOS Apple Silicon and Linux x86_64. Use when running headless Blender scenes via `ba` or `baku` MCP, setting `BAKU_RUNTIME_DIR` in sandboxes, or verifying signed releases (`SHA256SUMS`/`.sshsig`). Do not use for live GUI Blender MCP control (route to blender-mcp or rust-blender-mcp), procedural photo to bpy reconstruction (route to unrender), or Rust B-rep CAD (route to sculta). Triggers on: baku, psychoscript, ba cli, headless blender daemon, libbaku.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream targets macOS Apple Silicon and Linux x86_64 via Rust ba CLI/MCP + Psychoscript over in-process Blender 5.3 (GPL-3.0-or-later).
license: GPL-3.0-or-later
metadata:
  version: "1.0.0"
  source: https://github.com/anomalyco/baku
  upstream_commit: d067d1429c4ec4672171aa7a386afae710a8c881
  pinned_at: "2026-12-13"
---
# Baku (`anomalyco/baku`)

Source-pinned operator guide for `anomalyco/baku` (`GPL-3.0-or-later`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate anomalyco/baku (GPL-3.0-or-later), an agent-first headless Blender 5.3 warm daemon, `ba` CLI, and MCP server exposing the bpy API in confined JavaScript (Psychoscript) with exact rollback and snapshots on macOS Apple Silicon and Linux x86_64. Use when running headless Blender scenes via `ba` or `baku` MCP, setting `BAKU_RUNTIME_DIR` in sandboxes, or verifying signed releases (`SHA256SUMS`/`.sshsig`). Do not use for live GUI Blender MCP control (route to blender-mcp or rust-blender-mcp), procedural photo to bpy reconstruction (route to unrender), or Rust B-rep CAD (route to sculta). Triggers on: baku, psychoscript, ba cli, headless blender daemon, libbaku.
- **License & Boundary**: `GPL-3.0-or-later` (`libbaku.so` links in-process against Blender 5.3); keep zero upstream code vendored, verify `SHA256SUMS`/`.sshsig`, and gate installer scripts (`curl ... | sh`), daemon launch, MCP writes, and heavy renders with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Check `ba` CLI availability, OS/arch (`darwin-arm64` / `linux-x64`), and `GPL-3.0-or-later` isolation before installing**
3. **In restricted sandboxes where `~/.baku` is read-only, set `BAKU_RUNTIME_DIR=/tmp/baku` when invoking `ba`**
4. **Author scene mutations in confined Psychoscript (`anomalyco/psychoscript`) and use Baku snapshots for deterministic rollback**
5. **Verify downloaded release archives against `SHA256SUMS` and `.sig`/`.sshsig` signatures before execution**
6. **Gate `curl -fsSL https://anoma.ly/release/baku/cli/stable/install | sh`, warm daemon startup, MCP registration, and renders with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
