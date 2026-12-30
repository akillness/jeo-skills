# Upstream Provenance: `sparkjsdev/spark`

- **Repository**: <https://github.com/sparkjsdev/spark>
- **Homepage / Docs**: <https://sparkjs.dev/>
- **Branch**: `main`
- **Pinned Commit**: `6af54f082c6d11a39418e6ca50a17bccb45170c6` (`2026-12-25T18:38:07Z`)
- **Latest Release Tag**: `v2.5.0`
- **Pinned At**: `2026-12-30`
- **Verified License**: `MIT` (`LICENSE`)

## Runtime & Formats

- Package: `@sparkjsdev/spark` `2.5.0`, peer dependency `three >=0.180.0`, targeting WebGL2 browsers.
- Supported splat formats: `.PLY` (and compressed PLY), `.SPZ` (v4 streaming ZSTD decode via `zrip`), `.SPLAT`, `.KSPLAT`, `.SOG` (including SOG v3).
- Core exports (`src/index.ts`): `SparkRenderer`, `SplatMesh`, `SplatLoader`, `getSplatFileType`, `PackedSplats`, `ExtSplats`, `PagedSplats`, `SplatPager`, `SplatAccumulator`, `SplatGenerator`, `SplatModifier`, `SplatTransformer`, `Readback`, `transcodeSpz`, `writeSpz`, `dyno`.

## `v2.5.0` Highlights (`CHANGELOG.md`)

- Added SOG v3 support (`#506`).
- Replaced `ruzstd` with `zrip` for faster SPZ v4 ZSTD decompression (`#513`).
- Shared `SplatEditSdf` texture packing across `SplatMesh` instances (`#527`).
- Added `sortPrecision` float16 depth sorting option (default `32`) (`#510`).
- Added `trimAccumulators` to reclaim VRAM of oversized `SplatAccumulator` buffers (`#505`).
- Streaming SPZ v4 decoding as bytes arrive (`#524`).

## Build & Test Scripts (`package.json`)

- `npm run build` / `npm run build:wasm` / `npm run build-lod`
- `npm run test` (Vitest) / `npm run test:browser` (Playwright) / `npm run test:rust` (`cargo test --locked`)
- `npm run lint` (Biome) / `npm run lint:rust` (Clippy) / `npm run types` (`tsc`)

## Security Audit Notes

- Read-only inspection via GitHub API at pinned commit `6af54f082c6d11a39418e6ca50a17bccb45170c6`.
- Zero upstream source code, WASM binaries, or sample assets vendored into `jeo-skills`; zero remote pipe-to-shell installers documented.

## Sibling Routing

- Standard polygon Three.js scenes -> `threejs-fundamentals`
- Geospatial atmosphere and clouds -> `three-geospatial`
- Code-built Three.js showcase websites -> `open-3d-skills`
- Mesh repair and reconstruction -> `meshlab`
