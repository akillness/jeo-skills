# Upstream Provenance: `chingswy/unrender`

- **Repository**: <https://github.com/chingswy/unrender>
- **Pinned Commit**: `0f1eb8f4f62c10314caad7530e7ba924daabaa54` (`2026-12-11`)
- **License**: `MIT`
- **Primary Interface**: `workflow`

## Installation & Setup Channels

- Repository: `git clone https://github.com/chingswy/unrender.git`
- Upstream docs & rules: `SKILL.md`, `README.md`, `references/stages.md`, `references/rules.md`, `references/library.md`
- Local machine config (`env`, uncommitted): `BLENDER=` path and `PYTHON=` path + `requirements.txt`

## Key Architecture & Concepts

- **Pure Code Scene Synthesis**: Rebuilds photographs purely with `bpy` Python (meshes, shaders, lights) — zero photogrammetry or imported meshes.
- **Layered Visual Verification Loop**: Fixes camera/pose (`L0`), spatial layout (`L1`), white-model shapes (`L2`), and Cycles shaders/lighting (`L3-L4`) in sequence.
- **Multi-View Outputs**: Supports reference-camera validation, turntables (material/normal/wireframe), and driving/orbit camera videos.
- **Boundaries**: Route interactive MCP scene control to `blender-mcp` / `rust-blender-mcp`, game asset exports to `blender-gamedev-skills`, and browser 3D to `threejs-cinematic-scenes`.
