---
name: sculta
description: >
  Operate wrong-nebula/sculta, a ~1.7 MB native / ~0.8 MB WASM pure-Rust headless 3D polyhedral and B-rep CAD modeling engine, CLI (sculta / sculta-3d), and 4-tool MCP server (sculta-mcp: eval, inspect, tx, export) built for AI agents. Use when generating watertight 3D meshes via declarative Sculta-Pipe scripts with semantic selectors, running manifold CSG booleans, exporting GLB/STEP/3MF/STL/OBJ, rendering zero-GPU 4-view studio PNGs or SVG blueprints (sculta draw), or linting assembly contacts (sculta lint) without desktop Blender. Do not use when driving a live Blender GUI/Cycles/Eevee session (route to rust-blender-mcp or blender-mcp). Triggers on: sculta, sculta-3d, sculta-mcp, Sculta-Pipe, headless rust blender, pure rust 3d cad mcp, step glb 3mf export.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream runs via npm/npx (sculta-3d WASM), native Rust binary (cargo build --release), or optional sculta-server HTTP crate.
license: GPL-3.0
metadata:
  version: "1.0.0"
  source: https://github.com/wrong-nebula/sculta
  upstream_commit: c2d1aa94b5be42c4445678d0114efd30eaaed51a
  pinned_at: "2026-12-08"
---
# Sculta (`wrong-nebula/sculta`)

Source-pinned operator guide for `wrong-nebula/sculta` (GPL-3.0), providing verified workflows for headless pure-Rust 3D CAD/mesh generation, MCP wiring, and offline manifest preflight checks.

## When to use this skill

- Operate wrong-nebula/sculta, a ~1.7 MB native / ~0.8 MB WASM pure-Rust headless 3D polyhedral and B-rep CAD modeling engine, CLI (sculta / sculta-3d), and 4-tool MCP server (sculta-mcp: eval, inspect, tx, export) built for AI agents. Use when generating watertight 3D meshes via declarative Sculta-Pipe scripts with semantic selectors, running manifold CSG booleans, exporting GLB/STEP/3MF/STL/OBJ, rendering zero-GPU 4-view studio PNGs or SVG blueprints (sculta draw), or linting assembly contacts (sculta lint) without desktop Blender. Do not use when driving a live Blender GUI/Cycles/Eevee session (route to rust-blender-mcp or blender-mcp). Triggers on: sculta, sculta-3d, sculta-mcp, Sculta-Pipe, headless rust blender, pure rust 3d cad mcp, step glb 3mf export.
- Boundary: Gate `npm install` / `npx -y sculta-3d` package downloads, `cargo build --release`, MCP client registration (`sculta-mcp`), and optional `sculta-server` HTTP daemon launches with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Verify Node.js (`npx`) or Rust (`cargo`) availability and choose an approved runtime path:**
   - Zero-install WASM CLI: `npx -y sculta-3d eval --strict --out part.glb --render preview.png --draw blueprint.svg script.sculta`
   - Native binary build (~1.7–1.8 MB): clone `wrong-nebula/sculta` and run `cargo build --release`
3. **Author declarative `Sculta-Pipe` scripts using semantic selectors (`vertical`, `top_rim`, `bottom_rim`, `outer_rim`, `top`, `sides`) and explicit units (`units("mm")`), referencing `sculta spec` or `sculta spec --gbnf` for grammar rules**
4. **Validate geometry and assembly quality locally before export: run `sculta eval --strict --critique`, `sculta lint --json`, and `sculta inspect part.stl` to verify manifoldness, wall thickness, and contact graphs**
5. **Render zero-GPU 4-view studio previews (`sculta render --out preview.png`) or dimensioned vector blueprints (`sculta draw --out blueprint.svg`), and export `.glb`, `.step` (AP214), `.3mf`, `.stl`, or `.obj`**
6. **For MCP integration, register the 4-tool stdio server (`npx -y -p sculta-3d sculta-mcp`: `eval`, `inspect`, `tx`, `export`) only after user confirmation**
7. **Gate package installations, Rust builds, MCP config writes, and optional `sculta-server` HTTP/Docker daemons with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
