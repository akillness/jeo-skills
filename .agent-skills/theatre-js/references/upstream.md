# Theatre.js — Pinned Upstream Evidence

- **Repository**: <https://github.com/theatre-js/theatre>
- **Default branch**: `main`
- **Pinned commit**: `6ea82b938ea49609489f6377ded693ccc6ee8f5b` (committed `2024-04-11`)
- **Inspected version**: `v0.7.0`
- **Maintenance note**: Last commit on `main` was `2024-04-11` (not archived, low recent activity). Verify bundler/React/Three.js compatibility before adopting.

## Per-Package License Matrix (Verified in Upstream `package.json` & `LICENSE`)

| Package | Version | License (SPDX) | Production Bundling Guidance |
|---------|---------|----------------|------------------------------|
| `@theatre/core` | `0.7.0` | **`Apache-2.0`** | Safe for commercial production playback with exported JSON state. |
| `@theatre/r3f` | `0.7.0` | **`Apache-2.0`** | Peer-depends on `@react-three/fiber ^8.13.6`, React `>=17.0.2`, `three >=0.155.0`. For R3F v9 / React 19, prefer driving refs from `@theatre/core`. |
| `@theatre/studio` | `0.7.0` | **`AGPL-3.0-only`** | **Authoring UI only.** Keep in `devDependencies`, gate behind `import.meta.env.DEV`, and strip from proprietary production bundles! |

> Note: GitHub API reports `Apache-2.0` at the repo root, which masks the `AGPL-3.0-only` license inside `packages/studio/LICENSE` and `packages/studio/package.json`. Always audit per-package licenses!

## Routing & Differentiation Matrix

| Need | Route to |
|------|----------|
| Visual keyframe/curve timeline editor driving DOM, Three.js, or R3F props at runtime | **`theatre-js`** |
| Declarative UI state transitions, springs, shared-element morphs | `motion-primitives` (or `motion`) |
| Programmatic React/HTML video rendering to MP4 / Lambda | `remotion-best-practices` |
| TypeScript generator-based explainer / code-diff videos | `motion-canvas` |
| Python LaTeX / mathematical animation videos | `manim` |
| Core React Three Fiber scene setup & `useFrame` hygiene | `react-three-fiber` |
