---
name: threejs-cinematic-scenes
description: >
  Operate michaelheina/threejs-cinematic-skill-for-agents, a director-tuned Three.js (r187 + GLSL) cinematic scene and trailer skill plus 64-second 12-shot reference production (example/last-autumn-on-earth). Use when turning a reference image or concept frame into a filmed-look real-time Three.js scene or trailer cut to music, implementing a film-lens post chain (MSAA, fixed-noise SAO, volumetric clouds and god rays, oval anamorphic bokeh, depth-aware motion blur, halation, Hable filmic grade), running the AI-reference repaint look-dev loop, or executing headless Chrome verification and frame-by-frame 4K offline ffmpeg rendering. Do not use for interactive playable 3D game mechanics, combat, or inventory systems (route to threejs-game-skills or threejs). Triggers on: threejs-cinematic-scenes, cinematic threejs, film lens post chain threejs, last-autumn-on-earth, threejs trailer 4k render.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream example uses Node.js, Vite/npm, Three.js r187, headless Chrome, and ffmpeg.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/michaelheina/threejs-cinematic-skill-for-agents
  upstream_commit: 036ee2a878f27991a8a3116c3a365f62e2813811
  pinned_at: "2026-12-10"
---
# Three.js Cinematic Scenes (`michaelheina/threejs-cinematic-skill-for-agents`)

Source-pinned operator guide for `michaelheina/threejs-cinematic-skill-for-agents` (MIT), providing director-tuned Three.js r187 cinematic workflows, look-dev verification steps, and offline manifest preflight checks.

## When to use this skill

- Operate michaelheina/threejs-cinematic-skill-for-agents, a director-tuned Three.js (r187 + GLSL) cinematic scene and trailer skill plus 64-second 12-shot reference production (example/last-autumn-on-earth). Use when turning a reference image or concept frame into a filmed-look real-time Three.js scene or trailer cut to music, implementing a film-lens post chain (MSAA, fixed-noise SAO, volumetric clouds and god rays, oval anamorphic bokeh, depth-aware motion blur, halation, Hable filmic grade), running the AI-reference repaint look-dev loop, or executing headless Chrome verification and frame-by-frame 4K offline ffmpeg rendering. Do not use for interactive playable 3D game mechanics, combat, or inventory systems (route to threejs-game-skills or threejs). Triggers on: threejs-cinematic-scenes, cinematic threejs, film lens post chain threejs, last-autumn-on-earth, threejs trailer 4k render.
- Boundary: Third-party Pixabay audio assets are not bundled upstream; gate `npm install`, local preview servers, headless Chrome capture loops, external AI image/audio API calls, and 4K offline renders with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Inspect Node.js, npm, Chrome/Chromium, and `ffmpeg` availability before cloning `michaelheina/threejs-cinematic-skill-for-agents`**
3. **Read the reference image for lens focal length, sun elevation, atmospheric transmittance, palette, and scale cues, then write a concise look brief before coding**
4. **Scaffold the full film-lens post chain from day one (MSAA, fixed-noise SAO, volumetric shadowed in-scattering, oval anamorphic bokeh, depth-aware motion blur, halation, Hable filmic curve, split-tone grade, film grain) using `skills/threejs-cinematic-scenes/references/`**
5. **Block the hero camera, terrain, atmospheric sky/volumetric clouds, hero weathering shaders, and life/particles iteratively, comparing rendered stills side-by-side against the reference (and optional AI-repaint passes)**
6. **To inspect or build the 12-shot trailer example on demand: `cd example/last-autumn-on-earth && npm install && npm run build && npx serve dist`**
7. **Gate `npm install`, local servers, headless Chrome captures, 4K WebCodecs/`ffmpeg` offline renders, and external generative API calls with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Three.js `r187`/`r188` API migration & deterministic still notes: [../threejs-fundamentals/references/r187-r188-migration-notes.md](../threejs-fundamentals/references/r187-r188-migration-notes.md)
- Deterministic motion QA & loudness contract: [../video-production/references/deterministic-motion-qa.md](../video-production/references/deterministic-motion-qa.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
