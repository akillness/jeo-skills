# Upstream Provenance: `thrixel/build-world`

- **Repository**: <https://github.com/thrixel/build-world>
- **Homepage**: <https://thrixel.com>
- **Pinned Commit**: `0561cf209bd63c8476e57df69cd7a7260e6a46e7` (`2026-12-11`)
- **License**: `Apache-2.0`
- **Primary Interface**: `hybrid`

## Installation & Setup Channels

- Repository: `git clone https://github.com/thrixel/build-world.git`
- MCP & plugin configuration: `.mcp.json` (`uv`), `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `skills/build-world/SetupAndInstallationFlow.md`
- Engine playbooks & tools: `skills/build-world/engines/threejs/` (`smoke.mjs`, `capture.mjs`, `mobilecheck.mjs`, `profile.mjs`), `engines/roblox/`, `engines/unity/`, `engines/unreal/`

## Key Architecture & Concepts

- **Gauntlet Loop World Building**: Pairs coding agents for logic/interactions/scene layout with Thrixel `.glb`/`.fbx` 3D asset generation across Three.js, Roblox, Unity, and Unreal Engine.
- **HARD STOP 1 Budget Discipline**: Requires checking cube balance vs. planned assets before generation spend, then continuing gameplay/polish without payment interruptions.
- **Automated Three.js QA**: Ships Vite starter subsystems plus Playwright/visual scripts (`baseline.mjs`, `capture.mjs`, `contactsheet.mjs`, `imagediff.mjs`, `pixelstats.mjs`, `mobilecheck.mjs`).
- **Boundaries**: Route scroll-driven single-scene Three.js narratives to `build-threejs-scroll-worlds`, standalone engine tooling without Thrixel to `godot`/`unity-mcp`/`unreal-engine-skills`, and photo-to-Blender `bpy` synthesis to `unrender`.
