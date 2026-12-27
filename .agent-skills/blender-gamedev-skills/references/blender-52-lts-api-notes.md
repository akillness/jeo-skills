# Blender 5.2 LTS Python API Migration Notes

Clean-room compatibility checklist for updating legacy Blender 4.x `bpy` scripts to run reliably on Blender 5.2 LTS. Always verify against the installed Blender binary's `bpy` documentation before modifying production `.blend` files.

## Breaking Changes (Blender 3.x/4.x -> Blender 5.2 LTS)

| Legacy Pattern | Blender 5.2 LTS Pattern | Why It Breaks |
|----------------|-------------------------|---------------|
| `action.fcurves.new(...)` (4.x) | Slotted Actions channelbags + bind `animation_data.action_slot` | Direct `action.fcurves` creation was removed in Blender 5.x in favor of layered/slotted actions. |
| `scene.render.engine = 'BLENDER_EEVEE_NEXT'` (4.x) | `scene.render.engine = 'BLENDER_EEVEE'` | Engine enum identifier reverted to `'BLENDER_EEVEE'`. |
| `bsdf.inputs["Emission"]` / `["Specular"]` (3.x; renamed in 4.0) | `"Emission Color"` / `"Specular IOR Level"` | `Principled BSDF` sockets were renamed in Blender 4.0; legacy 3.x snippets still trigger `KeyError`. |
| `scene.node_tree` (4.x compositor) | `scene.compositing_node_group` | Compositor migrated from embedded `scene.node_tree` to a node group reference. |
| `blender -b -P script.py` | `blender -b --factory-startup --python-exit-code 1 -P script.py` | Without `--python-exit-code 1`, an uncaught Python exception still exits `0`, masking script failures in automation. |

## Headless Automation Rules

1. Pass `--factory-startup --python-exit-code 1` on automated runs so user preferences cannot skew renders and Python errors fail loudly.
2. Specify explicit GPU device flags for Cycles headless rendering when GPU hardware is approved; omitting them can silently fall back to slow CPU rendering.
3. Never rely on unverified 4.x snippets without running a quick smoke check against the exact installed Blender version.

## Related Skills

- Blender game-art pipeline pack: [`../SKILL.md`](../SKILL.md)
- Live Blender MCP bridge (`ahujasid/mcp-for-blender`, `GPL-3.0-or-later`): [`../../blender-mcp/SKILL.md`](../../blender-mcp/SKILL.md)
- Permissive Rust/PyO3 Blender MCP (`Apache-2.0`): [`../../rust-blender-mcp/SKILL.md`](../../rust-blender-mcp/SKILL.md)
