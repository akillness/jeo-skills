# Upstream Provenance: `xikhar/pixelcore`

- **Repository**: <https://github.com/xikhar/pixelcore>
- **Pinned Commit**: `d6ed15e496217985402e6ef0f6c37bb6d35d7b42` (`2026-12-05`)
- **License**: `MIT`
- **Primary Interface**: `hybrid`

## Installation & Setup Channels

- Upstream skills CLI: `npx skills add xikhar/pixelcore` (or copy `skills/pixelcore/` from a cloned repo)
- Self-test / project workflow: `scripts/new-project --kind <still|loop|film|game|character|ui> --size WxH`, `scripts/serve`, `scripts/shot --strict`, `scripts/record`, `scripts/build-single`, `scripts/selftest`

## Key Architecture & Concepts

- **Zero-Dependency WebGL2 + Web Audio Engine (`assets/engine/`)**: 146 plain ES modules implementing depth planes with parallax/haze, `paintSurface(shape, form, material)`, deferred 2D lighting (key angles, lamps, bounce, cast/contact shadow, shafts, reflection, bloom, palette snap), and procedural motion operators without sprite sheets.
- **Starter Pages & Headless Tooling**: Deliverable templates (`still.js`, `loop.js`, `game.js`, `character.js`, `ui.js`) paired with Node verification scripts (`ref`, `refkit`, `round`, `shot`, `record`, `look`, `rigid`, `node-run`, `build-single`, `harness`, `selftest`).
- **Boundaries**: Route blurry AI raster pixel-grid snapping to `mono-pix` or `sprite-gen`; gate upstream installs, local servers, headless Chrome runs, and MP4/GIF encodes with explicit user confirmation.
