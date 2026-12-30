# Upstream Provenance: `Mesh2Motion/mesh2motion-app`

- **Repository**: <https://github.com/Mesh2Motion/mesh2motion-app>
- **Assets Source Repo**: <https://github.com/Mesh2Motion/mesh2motion-assets>
- **Homepage / Live App**: <https://mesh2motion.org/> / <https://app.mesh2motion.org/>
- **Branch**: `main`
- **Pinned Commit**: `342da14956893dab0d2a4687588c2ce09f423e01` (`2026-11-29T15:22:23Z`)
- **Pinned At**: `2026-12-30`
- **Verified License**: `MIT AND CC0-1.0` (dual license; GitHub API reports `NOASSERTION` due to two license files)

## Dual License Breakdown

- `LICENSE-MIT.MD` — `MIT`: all application code and software.
- `LICENSE-CC0.MD` — `CC0-1.0`: core 3D models, blend files, rigs, and animations.
- Per-variation exception (`API.md`): community model variations in `/api/rigs/:rig_id/variations.json` declare explicit `license` and `attribution` fields (e.g., `CC-BY`). Show `attribution` whenever `license` is not `CC0`.

## Built-in Rig IDs (`API.md`)

`human`, `fox`, `bird`, `dragon`, `kaiju`, `spider`, `snake`, `fish`, `horse`

## Static Read-Only API (`src/api/StaticApi.ts`)

- Generated at build time into `dist/api/` via `vite-plugin-static-api.ts` (CORS `*`, OpenAPI 3 at `/api/openapi.json`).
- Endpoints: `/api/rigs.json`, `/api/rigs/:rig_id.json`, `/api/rigs/:rig_id/variations.json`, `/api/rigs/:rig_id/animations.json`.
- `M2M_API_BASE_URL` sets absolute URL prefixes during `npm run build`; unset produces root-relative paths.
- Unknown routes return standard HTML `404`, not JSON.

## Local Dev, Build, and Tests

- Runtime: Node.js 24 (`Dockerfile`: `node:24.11.0-alpine`), Vite `8.3.6`, Three.js `0.187.0`.
- Commands: `npm install`, `npm run dev` (port `5173`), `npm run build`, `npm run lint`, `npm test` (Vitest `BoneCategoryMapper`), `npx wrangler deploy` (explicit confirmation required).
- Docker Compose maps host `3000` -> container `5173`.

## Security Audit Notes

- Read-only inspection via GitHub API at pinned commit `342da14956893dab0d2a4687588c2ce09f423e01`.
- Zero upstream source code, binaries, models, rigs, or animations vendored into `jeo-skills`; zero remote pipe-to-shell installers documented.

## Sibling Routing

- C++ runtime skeletal playback -> `ozz-animation`
- ML auto-rigging -> `unirig`
- Video-to-Mixamo mocap -> `motion2mixamo`
- Pre-rig mesh repair/cleanup -> `meshlab`
