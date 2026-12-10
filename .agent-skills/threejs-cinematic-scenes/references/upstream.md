# Upstream Provenance: `michaelheina/threejs-cinematic-skill-for-agents`

- **Repository**: <https://github.com/michaelheina/threejs-cinematic-skill-for-agents>
- **Pinned Commit**: `036ee2a878f27991a8a3116c3a365f62e2813811` (`2026-12-10`)
- **License**: `MIT` (third-party Pixabay sound effects excluded)
- **Primary Interface**: `hybrid`

## Installation & Setup Channels

- Skill & reference tree: `skills/threejs-cinematic-scenes/` (`SKILL.md` + 11 references)
- Reference trailer demo (`Last Autumn on Earth`, 64s, 12 shots, Three.js r187 + GLSL): `cd example/last-autumn-on-earth && npm install && npm run build && npx serve dist`

## Key Architecture & Concepts

- **Director-Tuned Film Post Chain**: MSAA, fixed-noise SAO, volumetric shadowed in-scattering, oval anamorphic bokeh, depth-aware reprojection motion blur, subtle anamorphic streaks/ghosts, god rays, chromatic aberration, halation, Hable filmic curve, split-tone grade, and film grain.
- **Atmosphere, Terrain, & Hero Materials**: Raymarched volumetric cumulus/altocumulus/cirrus sky buffers, sun-height transmittance golden-hour lighting, log-polar terrain with baked shadows, alpha-to-coverage foliage, and weathered panel/rust shaders without harsh specular glare.
- **Look-Dev & 4K Offline Render Loop**: Stepped headless Chrome frame/flicker captures, A/B crops, AI-reference repaint loop, bar-synced trailer audio clock, and frame-by-frame 4K sub-frame motion blur via WebCodecs + `ffmpeg`.
- **Boundaries**: Route interactive 3D game loops/combat/AI to `threejs-game-skills` or `threejs`; gate installs, servers, captures, and renders with explicit user confirmation.
