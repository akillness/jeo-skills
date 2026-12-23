# Upstream Provenance: `guillermolg00/morphicons`

- **Repository**: <https://github.com/guillermolg00/morphicons>
- **Playground**: <https://www.morphicons.com>
- **Package**: `morphicons` (`v2.0.2`)
- **Branch**: `main`
- **Pinned Commit**: `8c3e3c7cd717b2381f8f35cf6c245afd80d8d7df` (`2026-10-24T06:41:34Z`)
- **Pinned At**: `2026-12-23`
- **Verified License**: `MIT` (`LICENSE`)

## Subpath Entrypoints

- `morphicons/react`, `morphicons/vue`, `morphicons/svelte`, `morphicons/react-native` — `<MorphIcon>` (optional framework peers)
- `morphicons/astro`, `morphicons/element` — Astro component and `<morph-icon>` custom element
- `morphicons/dom` — imperative `createMorph()` without a framework
- `morphicons/adapters` — `svgToIcon`, `maskTarget`, `canvasTarget`

## Icon Data Contract

- Icons are passed as data (`IconNode` arrays matching Lucide's format, or SVG `d` strings).
- When using Lucide, import from `lucide`, not `lucide-react`.

## Contributor Scripts (`package.json`)

- `bun test`, `bun run typecheck`, `bun run lint` (`biome check .`), `bun run build` (`tsdown` + Svelte/Astro build scripts), `bun run size` (`size-limit`).

## Security Notes

- Audited via GitHub API on `2026-12-23`; zero IOCs, zero Unicode tag/BiDi characters, zero native binaries, and zero runtime dependencies.

## Sibling Routing

- General React UI motion -> `motion-primitives`
- Static emoji artwork -> `fluentui-emoji`
- Keyframe timelines -> `theatre-js`
