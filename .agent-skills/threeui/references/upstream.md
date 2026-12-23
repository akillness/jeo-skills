# Upstream Provenance: `MengTo/threeui`

- **Repository**: <https://github.com/MengTo/threeui>
- **Package**: `@designcodeio/threeui` (`v1.2.0`)
- **CLI Subpackage**: `packages/cli` (`@designcodeio/threeui-cli` `v0.1.0`, `MIT`)
- **Branch**: `main`
- **Pinned Commit**: `68802d5428071ada5c20db8094b1649e6bb770ed` (`2026-09-01T04:17:37Z`)
- **Pinned At**: `2026-12-23`
- **Verified License**: `MIT` (Community code + Community assets); bundled fonts `OFL-1.1` (`FONT-LICENSES.md`); `caniuse-lite` `CC-BY-4.0`

## Community Catalog Inventory (Pinned README)

- 50 Community parent components
- 111 Community routes
- 141 free variant records + 23 singleton components (164 browse results)
- Complete Community implementation source and required ThreeUI-authored scene assets
- No authentication, account state, checkout runtime, Pro implementation, or Beta implementation

## Community vs Pro Boundary

- Community (`MengTo/threeui`) is `MIT` and login-free.
- ThreeUI Pro and Beta components are NOT included in this repository. `@designcodeio/threeui-cli` (`threeui` bin, MIT-licensed wrapper) connects after browser-based account authentication to install paid ThreeUI Pro component source.

## Build & Verification Scripts (`package.json`)

- `npm run dev` — Vite showcase
- `npm run audit:public` — publication boundary audit
- `npm run test` — Node test runner across sanitizer, public-boundary, library-package, release, and CLI tests
- `npm run build` — runs `test`, `build:site`, and `build:lib`

## Sibling Routing

- Custom declarative R3F scenes -> `react-three-fiber`
- Imperative Three.js fundamentals -> `threejs-fundamentals`
- MengTo recipe catalog -> `web-design`
- WebGL shaders/canvas effects -> `paper-shaders`, `canvas-ui`
