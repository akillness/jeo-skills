# Upstream Provenance: `Misakago/langcore-live2d-studio`

- **Repository**: <https://github.com/Misakago/langcore-live2d-studio>
- **Pinned Commit**: `5ea6521652015f29146110d086e4366d7b9bbce7` (`2026-12-10`)
- **License**: `MIT` (source code, WebGL2 engine, Physics3 solver, Studio UI, and `nb3-live2d-studio` skill; LangCore/语核酱 mascot character design and trademarks remain property of LangCore Tech)
- **Primary Interface**: `hybrid`

## Installation & Setup Channels

- Clone & install: `git clone https://github.com/Misakago/langcore-live2d-studio.git && npm install`
- Local dev & self-contained static build: `npm run dev` / `npm run build` (`tsc -b && vite build`, `base: './'`)
- Cloudflare Workers Static Assets deploy: `npx wrangler deploy` (`wrangler.jsonc`)

## Key Architecture & Concepts

- **47-Part Nano Banana 3 Rig**: Pixel-aligned RGBA decomposition (`scripts/process_rig.mjs` via `pngjs`) covering 7-layer jelly eyes, 6-layer AIUEO + VBridger mouth, earless face + negative-parallax ears, layered hair, outfit, and ribbons.
- **Zero-SDK WebGL2 Engine (`src/engine/`)**: 4x4 Cubic Bezier FFD, 1D Bezier path deformation, `Body -> Neck -> Head` FK, Hardware Stencil eye clipping, translucent brows/lashes over bangs, and bangs forehead cast shadows.
- **Physics3 & Local Privacy Face Tracking**: 10 coupled spring-pendulum chains (`src/engine/physics.ts`) plus bundled MediaPipe ARKit 52 + One-Euro adaptive filter + mic lip-sync + Privacy Mode (`src/engine/faceTracker.ts`).
- **Bundled `nb3-live2d-studio` Skill**: `.agents/skills/nb3-live2d-studio/SKILL.md` with 4 references (`nb3-part-decomposition.md`, `webgl2-rig-physics-anime.md`, `studio-ui-tracking-mobile.md`, `packaging-qa-cloudflare.md`).
- **Boundaries**: Swap LangCore mascot assets before commercial reuse; keep local Privacy Mode active; gate `npm install` and `wrangler deploy` with explicit user confirmation.
