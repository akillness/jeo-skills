---
name: threeui
description: >
  Operate MengTo/threeui (@designcodeio/threeui v1.2.0, MIT Community catalog), the open-source,
  login-free catalog of 50 parent WebGL/Three.js React components (111 routes, 141 free variants,
  23 singletons) with interactive controls and complete Community source. Use when browsing,
  running locally (npm run dev / npm run build), or auditing Community vs Pro boundaries: this
  MIT repo explicitly excludes ThreeUI Pro and Beta components, auth, and checkout, while
  packages/cli (@designcodeio/threeui-cli, MIT) requires browser account auth for paid ThreeUI
  Pro. Preserves OFL-1.1 bundled font notices (FONT-LICENSES.md) and CC-BY-4.0 caniuse-lite
  attribution. Differentiate from react-three-fiber (general R3F API), threejs-fundamentals
  (imperative Three.js), web-design (MengTo recipe catalog), paper-shaders, and canvas-ui.
  Triggers on: threeui, MengTo/threeui, @designcodeio/threeui, ThreeUI Community.
allowed-tools: Read Glob Grep Bash
compatibility: Node.js 20+ and npm for local Vite showcase/library builds. Offline preflight runs in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/MengTo/threeui
  upstream_commit: 68802d5428071ada5c20db8094b1649e6bb770ed
  pinned_at: "2026-12-23"
---

# ThreeUI Community (`MengTo/threeui`)

Source-pinned operator guide for `MengTo/threeui` (`@designcodeio/threeui` `v1.2.0`, `MIT`, commit `68802d5428071ada5c20db8094b1649e6bb770ed`). Covers the open-source login-free Community catalog and documents strict boundaries separating Community (`MIT`) from paid ThreeUI Pro (`@designcodeio/threeui-cli`). Zero upstream components, textures, or font files are vendored in `jeo-skills`.

## When to use this skill

- Running the open-source ThreeUI Community showcase locally or integrating selected Community React/Three.js components and free variants.
- Auditing publication boundaries, asset notices (`ASSET-LICENSES.md`), bundled font licenses (`FONT-LICENSES.md`, `OFL-1.1`), and `THIRD_PARTY_NOTICES.md` (`caniuse-lite` `CC-BY-4.0`).
- Explaining or gating the boundary between **ThreeUI Community** (`MIT`, login-free, 50 parent components / 111 routes / 141 free variants + 23 singletons) and **ThreeUI Pro** (paid, browser-authenticated via `@designcodeio/threeui-cli`).
- **Sibling Routing**:
  - General declarative React Three.js (`<Canvas>`, `useFrame`, `drei`): `react-three-fiber`
  - Framework-agnostic imperative Three.js scene setup: `threejs-fundamentals`
  - MengTo visual/motion recipe catalog: `web-design`
  - Standalone WebGL shaders and canvas effects: `paper-shaders` and `canvas-ui`
  - Animated non-3D React components: `magicui` and `react-bits`

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/threeui` to verify pinned SHA-256 digests in `references/source.json`.

2. **Enforce Community vs Pro licensing boundaries**:
   - The public `MengTo/threeui` repository contains **only** ThreeUI Community components, their required MIT-licensed scene assets, and zero authentication/checkout/Pro/Beta code.
   - `packages/cli` (`@designcodeio/threeui-cli`, `MIT`) is the installer for **paid ThreeUI Pro** components and requires browser-based account authentication. Never assume a Pro/Beta demo on `threeui.com` is MIT-licensed or present in this repo; obtain user approval before invoking `threeui` CLI login or paid downloads.

3. **Run local Community showcase and boundary checks**:
   - Inside an approved clone:
     ```bash
     npm install
     npm run dev
     npm run build
     ```
   - `npm run build` runs the test suite (including `public-boundary.test.mjs`, `community-sanitizers.test.mjs`, `library-package.test.mjs`), `audit:public`, Vite site build, and library build (`build:lib`).

4. **Preserve bundled font and third-party notices**:
   - `FONT-LICENSES.md` documents five bundled fonts licensed under **SIL Open Font License 1.1 (`OFL-1.1`)**: `Fragment Mono`, `Instrument Serif`, `Newsreader`, `Lexend`, and `Onest`.
   - `THIRD_PARTY_NOTICES.md` also covers React, Vite, Three.js (`MIT`), and `caniuse-lite` (`CC-BY-4.0`). Retain these notices when copying Community assets or fonts.

5. **Check WebGL lifecycle and GPU budget**:
   - Ensure mounted ThreeUI scenes dispose geometries, materials, textures, and animation frames on unmount, and test fallback behavior on mobile/low-GPU devices or reduced-motion settings.

## Examples

- **Inspect Community catalog and run audit/build checks**:
  ```bash
  git clone https://github.com/MengTo/threeui.git
  git -C threeui checkout 68802d5428071ada5c20db8094b1649e6bb770ed
  cd threeui && npm install && npm run audit:public && npm run build
  ```
- **Verify a local `MengTo/threeui` checkout**:
  ```bash
  python3 scripts/preflight.py --repo /abs/path/to/threeui --json
  ```

## Best practices

- Verify whether a component belongs to Community (present in `MengTo/threeui`) before promising MIT reuse; keep ThreeUI Pro clearly marked as paid and separately licensed.
- Do not vendor bulk textures, preview videos, or font files into `jeo-skills`.
- Use `react-three-fiber` when authoring custom scenes from scratch and `threeui` when adopting or inspecting ThreeUI Community components.

## References

- [references/upstream.md](references/upstream.md) — pinned commit metadata, Community inventory, Pro CLI boundary, and font/asset notices.
- [references/source.json](references/source.json) — SHA-256 digests and GitHub blob URLs for audited upstream files.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — authored routing, Community-vs-Pro boundary, and font-license eval scenarios.
