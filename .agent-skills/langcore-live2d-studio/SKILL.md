---
name: langcore-live2d-studio
description: >
  Operate Misakago/langcore-live2d-studio, a zero-SDK browser-native WebGL2 Live2D Studio and nb3-live2d-studio Agent Skill (47-part Nano Banana 3 RGBA decomposition, 4x4 Cubic Bezier FFD, WebGL2 hardware stencil masking, Physics3 10-chain coupled pendulums, local MediaPipe ARKit 52 privacy face tracking, and 5-language MD3/Apple HIG desktop+mobile UI). Use when rigging a 2D character sheet into a WebGL2 Live2D avatar, running scripts/process_rig.mjs, building a zero-CDN static Live2D bundle, running Playwright WebGL QA, or deploying to Cloudflare Workers Static Assets. Do not use for 3D skeletal rigging (route to unirig or motion2mixamo). Triggers on: langcore-live2d-studio, nb3-live2d-studio, zero-sdk live2d, webgl2 live2d, 47-part rig, arkit 52 live2d.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream runs in Node.js/Vite/TypeScript with WebGL2 and optional Playwright or Wrangler CLI.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/Misakago/langcore-live2d-studio
  upstream_commit: 5ea6521652015f29146110d086e4366d7b9bbce7
  pinned_at: "2026-12-10"
---
# LangCore Live2D Studio (`Misakago/langcore-live2d-studio`)

Source-pinned operator guide for `Misakago/langcore-live2d-studio` (MIT source/skill; LangCore mascot trademarks remain property of LangCore Tech), covering zero-SDK WebGL2 2.5D rigging, Physics3, local ARKit 52 face tracking, and offline manifest preflight checks.

## When to use this skill

- Operate Misakago/langcore-live2d-studio, a zero-SDK browser-native WebGL2 Live2D Studio and nb3-live2d-studio Agent Skill (47-part Nano Banana 3 RGBA decomposition, 4x4 Cubic Bezier FFD, WebGL2 hardware stencil masking, Physics3 10-chain coupled pendulums, local MediaPipe ARKit 52 privacy face tracking, and 5-language MD3/Apple HIG desktop+mobile UI). Use when rigging a 2D character sheet into a WebGL2 Live2D avatar, running scripts/process_rig.mjs, building a zero-CDN static Live2D bundle, running Playwright WebGL QA, or deploying to Cloudflare Workers Static Assets. Do not use for 3D skeletal rigging (route to unirig or motion2mixamo). Triggers on: langcore-live2d-studio, nb3-live2d-studio, zero-sdk live2d, webgl2 live2d, 47-part rig, arkit 52 live2d.
- Boundary: Replace the bundled LangCore (语核酱) mascot character textures with original character artwork before commercial publishing; default to local Privacy Mode (dark landmark mesh without webcam video preview); gate `npm install`, webcam/mic access, and `npx wrangler deploy` with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Inspect Node.js/npm availability and clone `Misakago/langcore-live2d-studio` before installing dependencies (`npm install`)**
3. **Follow the 6-phase `.agents/skills/nb3-live2d-studio/SKILL.md` workflow and its 4 reference guides when adapting a new character sheet:**
   - Extract 47 pixel-aligned RGBA layers (`scripts/process_rig.mjs` + `pngjs`) into `public/model/`
   - Configure `Body -> Neck -> Head` forward kinematics, 4x4 Cubic Bezier FFD, Hardware Stencil eye clipping, and translucent brows/lashes (`src/engine/`)
   - Tune 10-chain Physics3 coupled pendulums (`src/engine/physics.ts`) and local MediaPipe ARKit 52 + One-Euro filtering (`src/engine/faceTracker.ts`)
4. **Preview locally with `npm run dev` and build a zero-CDN static bundle (`base: './'`) via `npm run build`**
5. **Run desktop & mobile Playwright WebGL visual QA checks before deploying static assets via `npx wrangler deploy`**
6. **Gate `npm install`, webcam/microphone permissions, and Cloudflare `wrangler deploy` publishes with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
