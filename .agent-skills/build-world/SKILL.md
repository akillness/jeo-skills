---
name: build-world
description: >
  Operate thrixel/build-world, the Apache-2.0 multi-engine 3D world-building operator and Gauntlet Loop workflow for Three.js, Roblox, Unity, and Unreal Engine powered by Thrixel .glb/.fbx assets, Three.js visual QA harnesses (smoke.mjs, capture.mjs, imagediff.mjs, mobilecheck.mjs, profile.mjs), and thrixel.world browser publishing. Use when building interactive 3D worlds across supported engines or managing Thrixel cube budgets and world publishing. Do not use for single-world scroll choreography (route to build-threejs-scroll-worlds), standalone engine setup without Thrixel (route to godot, unity-mcp, or unreal-engine-skills), or photo-to-Blender Cycles bpy code synthesis (route to unrender). Triggers on: build-world, thrixel, thrixel.world, gauntlet loop, goal to game.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream uses uv for the Thrixel MCP connector plus Node/Vite (Three.js), Luau/Python (Roblox), Unity, or Unreal Engine toolchains.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/thrixel/build-world
  upstream_commit: 0561cf209bd63c8476e57df69cd7a7260e6a46e7
  pinned_at: "2026-12-11"
---
# Build World (`thrixel/build-world`)

Source-pinned operator guide for `thrixel/build-world` (`Apache-2.0`), providing verified multi-engine workflows, Thrixel cube-budget boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate thrixel/build-world, the Apache-2.0 multi-engine 3D world-building operator and Gauntlet Loop workflow for Three.js, Roblox, Unity, and Unreal Engine powered by Thrixel .glb/.fbx assets, Three.js visual QA harnesses (smoke.mjs, capture.mjs, imagediff.mjs, mobilecheck.mjs, profile.mjs), and thrixel.world browser publishing. Use when building interactive 3D worlds across supported engines or managing Thrixel cube budgets and world publishing. Do not use for single-world scroll choreography (route to build-threejs-scroll-worlds), standalone engine setup without Thrixel (route to godot, unity-mcp, or unreal-engine-skills), or photo-to-Blender Cycles bpy code synthesis (route to unrender). Triggers on: build-world, thrixel, thrixel.world, gauntlet loop, goal to game.
- **Boundary**: Enforce `HARD STOP 1` cube-budget confirmation before generating Thrixel assets, and gate `uv`/`.mcp.json` connector writes, package installs, and `thrixel.world` public publishing with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Inspect target engine requirements and local tools (`uv`, `node`, `python3`, `git`, and engine-specific Unity/Unreal/Roblox setup) before configuring `.mcp.json`**
3. **Run `HARD STOP 1` cube-budget planning before generating `.glb`/`.fbx` assets so planned asset spend stays within the user's approved budget**
4. **Follow the engine-specific playbooks (`engines/threejs/threejs.md` & `PROCESS.md`, `engines/roblox/roblox.md`, `engines/unity/unity.md`, `engines/unreal/`) inside the Gauntlet Loop**
5. **For Three.js prototypes, validate builds and screenshots with upstream QA helpers (`smoke.mjs`, `capture.mjs`, `imagediff.mjs`, `mobilecheck.mjs`, `profile.mjs`, `feeltest.mjs`)**
6. **Gate Thrixel cube spending, paid top-ups, `uv` MCP registration, dependency installs, and public `thrixel.world` publishing with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
