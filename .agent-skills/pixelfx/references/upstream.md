# Upstream Provenance: `patch-gg/pixelfx`

- **Repository**: <https://github.com/patch-gg/pixelfx>
- **Pinned Commit**: `5294518ce7c72e48b6100a744596e0acf57f2826` (`2026-11-12`)
- **License**: `MIT`
- **Primary Interface**: `hybrid`

## Installation & Setup Channels

- JS package install: `npm i github:patch-gg/pixelfx`
- Sprite-sheet & GIF CLI: `node tools/render.mjs <effect> --sheet` / `node tools/sheets.mjs`
- Claude Code plugin: `/plugin marketplace add patch-gg/pixelfx` then `/plugin install pixelfx@pixelfx`

## Key Architecture & Concepts

- **244 Code-Written Pixel VFX**: Composes `createFrame`, `clearFrame`, `createFx`, `createAct`, and `composite` with customizable hex-ramp `palette` overrides and zero runtime dependencies.
- **Acted Combat Timing & Engine Export**: 61 acted effects + 12 combos encode `poses`, `windup`, `recovery`, and hitstop `hits`; `tools/render.mjs` emits transparent PNGs + Aseprite JSON (`meta.pixelfx`) for Godot, Unity, Phaser, and GameMaker.
- **Boundaries**: Route full procedural WebGL2 lit pixel scenes/games to `pixelcore` or AI raster quantization to `mono-pix`; gate installs and batch renders with user confirmation.
