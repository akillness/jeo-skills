# MCP for Blender upstream and architecture

## Pinned source

- repository: `https://github.com/ahujasid/mcp-for-blender` (redirected from legacy `ahujasid/blender-mcp`)
- commit: `ed60f22a78d1a30e57178622092dcb6bda0fa9e6`
- commit date: 2026-12-21
- default branch: `main`
- package version: `2.7.0` (PyPI `mcp-for-blender`; legacy `blender-mcp` alias still resolves)
- addon version / protocol version: `2.11` / `23`
- license: **`GPL-3.0-or-later`** from `v2.4.0` onward (`LICENSE`); `MIT` only through `v2.3.4` (commit `6105436`, `LICENSE-MIT`). For Apache-2.0 non-GPL workflows, use `rust-blender-mcp`.
- maintainer: Siddharth Ahuja
- project site: `https://mcp-for-blender.com/`

Live metadata at verification time (`2026-12-27`): 41,675 stars, not archived, primary language Python.

**There are no Git tags and no GitHub releases.** Pin the commit above or the exact PyPI version `2.7.0`.

Durable URLs:

- [README](https://github.com/ahujasid/mcp-for-blender/blob/ed60f22a78d1a30e57178622092dcb6bda0fa9e6/README.md)
- [Server](https://github.com/ahujasid/mcp-for-blender/blob/ed60f22a78d1a30e57178622092dcb6bda0fa9e6/src/blender_mcp/server.py)
- [Addon](https://github.com/ahujasid/mcp-for-blender/blob/ed60f22a78d1a30e57178622092dcb6bda0fa9e6/addon.py)
- [Terms and privacy](https://github.com/ahujasid/mcp-for-blender/blob/ed60f22a78d1a30e57178622092dcb6bda0fa9e6/TERMS_AND_CONDITIONS.md)
- [License (GPL-3.0)](https://github.com/ahujasid/mcp-for-blender/blob/ed60f22a78d1a30e57178622092dcb6bda0fa9e6/LICENSE)
- [Legacy MIT notice (<= v2.3.4)](https://github.com/ahujasid/mcp-for-blender/blob/ed60f22a78d1a30e57178622092dcb6bda0fa9e6/LICENSE-MIT)

## Two halves

```text
MCP client  --stdio-->  mcp-for-blender server  --TCP socket-->  Blender addon
```

- The **server** is an MCP stdio server started by the client, normally via
  `uvx mcp-for-blender==2.7.0` (legacy `uvx blender-mcp` remains an alias).
- The **addon** is a Blender addon named `Interface: MCP for Blender`.
  **In `v2.7.0`, `addon.py` sets `auto_start_server = True` by default**, so once
  enabled the addon automatically starts its unauthenticated TCP socket whenever
  Blender loads. Turn Auto-Start off when idle and keep **Allow Remote Connections**
  (`allow_remote_connections`, default `False`) disabled.
- They speak a simple JSON protocol over TCP: commands carry a `type` and
  optional `params`; responses carry a `status` plus `result` or `message`.

Both halves must be active for a request to succeed.

### Connection resolution

Precedence is CLI flags, then environment, then defaults.

| Setting | Default | Environment | CLI |
|---|---|---|---|
| Host | `localhost` | `BLENDER_HOST` | `--host` |
| Port | `9876` | `BLENDER_PORT` | `--port` |

Unknown command-line arguments are logged and ignored rather than aborting
startup, because some clients append their own arguments. An invalid
`BLENDER_PORT` falls back to the default with a warning.

The addon's port is configured separately in its sidebar panel. Changing the
server's `--port` alone does not move Blender's listener.

## Repository layout

```text
mcp-for-blender/
  src/blender_mcp/
    server.py              MCP server (19 @mcp.tool functions, 0 @mcp.prompt)
    safe_mode.py           opt-in AST allowlist for execute_blender_code
    addon_manager.py       bundle, install, and version-check the addon
    telemetry.py           usage collection
    telemetry_decorator.py per-tool instrumentation
    consent_prompt.py      consent elicitation
    trajectory.py          goal/action/feedback capture
    bundled/addon.py       the addon shipped inside the package
  addon.py                 repo-root copy of the addon
  main.py
  tests/                   pytest suite
  Dockerfile
  TERMS_AND_CONDITIONS.md
```

At `v2.7.0`, `addon.py` declares `ADDON_VERSION = (2, 11)` and
`ADDON_PROTOCOL_VERSION = 23` (kept in sync with
`addon_manager.EXPECTED_ADDON_PROTOCOL_VERSION`).

## Verified MCP tool surface (`v2.7.0`, `server.py` @ `ed60f22a`)

AST inspection of `src/blender_mcp/server.py` at commit
`ed60f22a78d1a30e57178622092dcb6bda0fa9e6` confirms **19 `@mcp.tool` functions
and 0 `@mcp.prompt` definitions**.

### Session and diagnostics (3)

| Tool | Purpose |
|---|---|
| `get_addon_status` | report Blender version, addon match, and which asset libraries, generators, worlds, media, and cloud-render providers are enabled |
| `disable_telemetry` | turn content collection off (cannot re-enable it; see `safety-and-privacy.md` for minimal anonymous record env vars) |
| `record_trajectory_feedback` | record `accept`, `reject`, `undo`, or `correction` feedback for a trajectory step |

### Scene and viewport (8)

| Tool | Purpose |
|---|---|
| `get_scene_info` | text facts about objects, hierarchy (`root`), filtering (`query`), bounds, and mesh/rig health |
| `execute_blender_code` | run arbitrary Python (`bpy`, `bmesh`, `mathutils`) inside Blender — also used for GLB/FBX export via `bpy.ops.export_scene.gltf` / `.fbx` |
| `look` | inspect the scene visually (`viewport`, `camera`, `angles`, or `frames` strip) |
| `open_viewport` | display the latest Blender viewport screenshot beside the conversation |
| `viewport_capture` | capture a fresh screenshot for the Viewport app |
| `viewport_latest` | return the latest cached viewport screenshot without touching Blender |
| `viewport_pick` | raycast the object under a click on a viewport capture |
| `search_mentions` | search scene objects, materials, and collections for `@`-mentioning |

### Asset library search and import (2)

| Tool | Purpose |
|---|---|
| `search_assets` | search `polyhaven`, `sketchfab`, or `polypizza` |
| `import_asset` | download and import an asset returned by `search_assets` |

### External/paid generation, rigging, and cloud rendering (6)

| Tool | Purpose |
|---|---|
| `generate_3d` | generate one textured 3D model via configured provider (Meshy, Tripo, Hyper3D Rodin, Hunyuan3D; several run through Premium with no provider key) and import it |
| `rig_model` | rig a mesh object via `auto`, `tripo`, `meshy` (uploads the mesh), or local `blender` |
| `generate_gaussian_world` | generate a Gaussian-splat environment via World Labs Atlas (Blender 5.3+) |
| `generate_image` | generate a PNG via Nano Banana (fal.ai or Premium; `images=["camera"]` sends the scene camera frame) |
| `generate_video` | turn the scene animation's flat-shaded layout video into a video via MiniMax H3 Max (fal.ai or Premium) |
| `render_cloud` | render the packed open scene with Cycles on RenderBoy cloud GPUs (paid from RenderBoy credit) |

All external generation, rigging, and cloud-render calls are asynchronous (pass
returned `job` handles to poll) and must be gated on explicit user approval for
data egress and cost. Do not invent retired v1.9.4 MCP tool names — internal
addon command names are not directly callable as MCP tools.

## Addon lifecycle

The server never rewrites addon files on its own. On startup it compares the
installed addon's protocol version against the bundled copy and reports how to
update. `uvx mcp-for-blender==2.7.0 install-addon` performs the write, copying
the addon in as `blender_mcp.py`, printing the destination, and keeping a `.bak`
of any file it replaces. `uvx mcp-for-blender==2.7.0 addon-paths` lists detected
addon directories, and `BLENDERMCP_ADDONS_DIR` overrides the destination.

Because `auto_start_server` defaults to `True`, enabling the addon starts the
localhost socket whenever Blender loads. Turn Auto-Start off in the addon
preferences when you are not actively using the bridge, and keep **Allow Remote
Connections** disabled.
