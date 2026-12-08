---
name: rust-blender-mcp
description: >
  Operate EL4CTEO/rust-blender-mcp, an Apache-2.0 Rust/PyO3 MCP server and Blender 4.2+ extension delivering 21 typed scene/modeling/material/UV/bake/render/export tools, transactional batch undo/rollback (up to 200 ops), and guarded Python execution (--exec off|guarded|full, --read-only). Use when installing @el4cteo/rust-blender-mcp or cargo rust-blender-mcp, running rust-blender-mcp install/doctor, registering the MCP server with Claude/Codex clients, or tunneling remote Blender bridges over SSH. Do not use for zero-Blender headless CAD modeling (route to sculta) or unofficial zero-code Windows binary lures (e.g., liebridunin1973/meshmuse). Triggers on: rust-blender-mcp, @el4cteo/rust-blender-mcp, fast blender mcp rust, blender 21 typed mcp tools, BMCP_EXEC, BMCP_READ_ONLY.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream runs on Windows, Linux, and macOS with Blender 4.2+ via npm (@el4cteo/rust-blender-mcp) or Cargo (rust-blender-mcp).
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/EL4CTEO/rust-blender-mcp
  upstream_commit: 9feab48b0562fda7ccab701a8498ae91c248ac11
  pinned_at: "2026-12-08"
---
# Rust Blender MCP (`EL4CTEO/rust-blender-mcp`)

Source-pinned operator guide for `EL4CTEO/rust-blender-mcp` (Apache-2.0), providing verified installation workflows, execution guardrails, and offline manifest preflight checks.

## When to use this skill

- Operate EL4CTEO/rust-blender-mcp, an Apache-2.0 Rust/PyO3 MCP server and Blender 4.2+ extension delivering 21 typed scene/modeling/material/UV/bake/render/export tools, transactional batch undo/rollback (up to 200 ops), and guarded Python execution (--exec off|guarded|full, --read-only). Use when installing @el4cteo/rust-blender-mcp or cargo rust-blender-mcp, running rust-blender-mcp install/doctor, registering the MCP server with Claude/Codex clients, or tunneling remote Blender bridges over SSH. Do not use for zero-Blender headless CAD modeling (route to sculta) or unofficial zero-code Windows binary lures (e.g., liebridunin1973/meshmuse). Triggers on: rust-blender-mcp, @el4cteo/rust-blender-mcp, fast blender mcp rust, blender 21 typed mcp tools, BMCP_EXEC, BMCP_READ_ONLY.
- Boundary: Use ONLY official `EL4CTEO/rust-blender-mcp` channels (`@el4cteo/rust-blender-mcp` on npm or `rust-blender-mcp` on crates.io); NEVER download opaque zero-code Windows `.zip`/`.exe` Blender bridge lures such as `liebridunin1973/meshmuse`. Keep `--exec guarded` (or `--exec off` / `--read-only`) by default, keep `BMCP_TCP_LISTEN` bound to `127.0.0.1` behind SSH tunnels, and gate npm/cargo installs, `rust-blender-mcp install`, MCP registration, `--exec full`, and remote TCP connections with user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Verify provenance against official `EL4CTEO/rust-blender-mcp` before installing; reject zero-code Windows archive lures such as `liebridunin1973/meshmuse`**
3. **Install the CLI and Blender 4.2+ extension after user confirmation:**
   - `npm install -g @el4cteo/rust-blender-mcp` (or `cargo install rust-blender-mcp`)
   - `rust-blender-mcp install` to install the extension into Blender, then verify with `rust-blender-mcp doctor`
4. **Register the stdio MCP server in your client after confirmation (e.g., `claude mcp add --scope user blender -- rust-blender-mcp`) and verify the bridge in Blender's 3D Viewport sidebar (`N` -> `MCP`)**
5. **Prefer the 21 typed tools (`scene`, `inspect`, `look`, `measure`, `object`, `modifier`, `mesh_edit`, `material`, `nodes`, `uv`, `bake`, `assets`, `animate`, `stage`, `render`, `file`, `undo`, `session`, `batch`) over arbitrary `exec`, keeping `--exec guarded` or `--read-only` unless `--exec full` is explicitly approved**
6. **For remote Blender instances, bind `BMCP_TCP_LISTEN=127.0.0.1:<port>` over loopback and forward via `ssh -N -L ...` before passing `--connect` and `--token`**
7. **Gate package installs, Blender extension writes, MCP config mutations, `--exec full`, and remote TCP bridges with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
