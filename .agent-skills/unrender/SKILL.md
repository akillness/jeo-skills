---
name: unrender
description: >
  Operate chingswy/unrender, the MIT agent skill that converts one or more reference photographs into pure procedural Blender Python (`bpy`) code (every mesh, material, and light is code — zero 3D reconstruction or imported models) and iteratively renders and compares photorealistic Cycles frames, turntables, or novel-view videos across layered stages (L0 camera, L1 layout, L2 white-model geometry, L3-L4 materials/lighting). Use when rebuilding a scene photograph into procedural bpy code. Do not use for interactive live Blender MCP edits (route to blender-mcp or rust-blender-mcp), game-art glTF pipelines (route to blender-gamedev-skills), or WebGL Three.js scenes (route to threejs-cinematic-scenes). Triggers on: /unrender, unrender, photo to bpy, procedural blender cycles, render compare loop.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream targets Blender (Cycles), Python 3, requirements.txt, and tmux-agent-team stage orchestration.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/chingswy/unrender
  upstream_commit: 0f1eb8f4f62c10314caad7530e7ba924daabaa54
  pinned_at: "2026-12-11"
---
# Unrender (`chingswy/unrender`)

Source-pinned operator guide for `chingswy/unrender` (`MIT`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate chingswy/unrender, the MIT agent skill that converts one or more reference photographs into pure procedural Blender Python (`bpy`) code (every mesh, material, and light is code — zero 3D reconstruction or imported models) and iteratively renders and compares photorealistic Cycles frames, turntables, or novel-view videos across layered stages (L0 camera, L1 layout, L2 white-model geometry, L3-L4 materials/lighting). Use when rebuilding a scene photograph into procedural bpy code. Do not use for interactive live Blender MCP edits (route to blender-mcp or rust-blender-mcp), game-art glTF pipelines (route to blender-gamedev-skills), or WebGL Three.js scenes (route to threejs-cinematic-scenes). Triggers on: /unrender, unrender, photo to bpy, procedural blender cycles, render compare loop.
- **Boundary**: Gate Blender Cycles renders, sub-session/tmux team spawns, and Python dependency installs with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Check local `Blender` binary (`BLENDER=` / `/Applications/Blender.app`), Python environment, and optional `tmux-agent-team` availability before starting stages**
3. **Progress strictly layer-by-layer (L0 camera solve -> L1 layout boxes -> L2 white-model geometry -> L3-L4 procedural shaders/lighting) per `references/stages.md` and `references/rules.md`**
4. **Ensure all geometry, materials, and lighting are authored as clean procedural `bpy` Python modules with zero imported external mesh assets**
5. **Render reference-camera views in Cycles, compare visually against source photos, and refine code deterministically before turntable/novel-view video passes**
6. **Gate Cycles renders, `tmux-agent-team` sub-session spawns, and `pip install -r requirements.txt` with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
