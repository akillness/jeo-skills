# Shader Study References, Clean-Room Gate & GLSL Quick Reference

External shader learning and inspiration resources to support `game-vfx` specifications. Study math and algorithms cleanly; do not paste unlicensed code into shipped games.

## Curated Resources & License Gates

| Resource | URL | Focus | Strict License Gate |
| --- | --- | --- | --- |
| Shadertoy | <https://www.shadertoy.com> | Interactive GLSL shader library covering SDFs, noise, ray marching, caustics, distortion, and post-processing. | **Default license is CC BY-NC-SA 3.0 (Non-Commercial, ShareAlike)** unless an individual shader explicitly states MIT, CC0, or public domain in its source header/comments. **Do NOT copy-paste Shadertoy code into commercial or non-ShareAlike builds.** Study the mathematical technique and reimplement cleanly. |
| The Book of Shaders | <https://thebookofshaders.com> | Free interactive GLSL textbook covering shaping functions, colors, 2D matrices, patterns, value/gradient/cellular noise, and fBm fractals. | Study concepts and mathematical fundamentals freely. Verify the repository/chapter license before copying any verbatim book code or example assets into commercial distributions. |

Before shipping shaders inspired by external references, run [audit-reference-originality](../../audit-reference-originality/SKILL.md) to verify originality and clean attribution records.

## Clean-Room Reimplementation Checklist

1. **Inspect the license header first**: Read comments, license metadata, and linked repos before saving or adapting any shader. Treat missing license notes on Shadertoy as **CC BY-NC-SA 3.0**.
2. **Separate math from creative code**: Write down the underlying concept (e.g., radial SDF mask, Voronoi distance, Fresnel rim falloff, scrolling FBM erosion) rather than copying variable names, magic constants, or shader structure verbatim.
3. **Author fresh engine-native code**: Reimplement directly in your target pipeline (HLSL/URP Shader Graph, Godot Shading Language, WGSL, Three.js GLSL) wired to your `game-vfx` lifecycle phases, uniforms, and quality-tier flags.
4. **Enforce mobile/target GPU budgets**: Check ALU/texture taps, branching, and overdraw on the oldest supported device; keep ray-march steps bounded (4–8 starting tier) and downsample blur/bloom passes.
5. **Log provenance when explicitly licensed**: If you intentionally adapt an MIT/CC0/BSD shader snippet, record its author, URL, license text, and date in `CREDITS.md` / `THIRD_PARTY_NOTICES.md`.

## Offline GLSL Shaping & Noise Quick Reference

Common clean-room math primitives (adapt syntax for HLSL/WGSL: `mix` ↔ `lerp`, `fract` ↔ `frac`, `mod` ↔ `fmod`, `atan(y,x)` ↔ `atan2(y,x)`):

| Operation | Formula / Pattern | Typical VFX Use |
| --- | --- | --- |
| Hard threshold | `step(edge, x)` | Sharp slash edges, hard alpha cutout, quantized cel bands. |
| Soft band / dissolve edge | `smoothstep(e0, e1, x)` | Feathered glow rings, erosion masks, soft particle fade. |
| Repeat UV tile | `fract(uv * scale)` | Scrolling sparks, tiled energy strips, repeating scanlines. |
| Blend / color ramp | `mix(a, b, t)` | Core-to-ember color gradient, phase interpolation. |
| Safe clamp | `clamp(x, 0.0, 1.0)` | Preventing NaN/negative bloom or over-saturated alpha. |
| Gamma / falloff curve | `pow(max(x, 0.0), k)` | Tight hot core (`k = 2..8`) or broad aura (`k = 0.5`). |
| Periodic wrap | `mod(x, period)` | Looping pulse timers, wrapped polar angles. |
| Radial 2D SDF | `length(p) - r` | Shockwave rings, soft aura discs, circular hit flashes. |
| Box 2D SDF | `vec2 q = abs(p) - b; length(max(q, 0.0)) + min(max(q.x, q.y), 0.0)` | Rectangular telegraphs, panel wipes, shield panes. |
| Oriented ring mask | `1.0 - smoothstep(w * 0.5, w, abs(length(p) - r))` | Expanding impact ring driven by shared normalized phase time. |

### Procedural Noise & fBm Budgeting
- **Value / Simplex / Gradient noise**: Prefer pre-baked tileable grayscale noise textures for mobile/low-tier VFX over per-pixel procedural noise evaluation.
- **Worley / Cellular (Voronoi)**: Good for caustics, energy shields, and crack masks; expensive in 3D or multi-tap fragment loops — bake to 2D texture when static.
- **fBm octaves**: Sum `amp * noise(p * freq)` with halving amplitude (`gain = 0.5`) and doubling frequency (`lacunarity = 2.0`). Cap at **2–3 octaves** for real-time transparent VFX layers (4+ octaves only for baked assets or verified desktop budgets).
- **Reduced-motion / low-tier tie-in**: Expose a uniform scale factor for UV scroll speed and flash intensity so reduced-motion mode replaces rapid strobing noise with a steady silhouette cue.
