---
name: morphicons
description: >
  Operate guillermolg00/morphicons (v2.0.2, MIT), the zero-runtime-dependency (~7 KB gzip) SVG
  icon morphing library with spring physics for stroked and filled icons across React, Vue,
  Svelte, React Native, Astro, Web Component (<morph-icon>), vanilla DOM (createMorph), and
  adapter targets (svgToIcon, maskTarget, canvasTarget). Use when wiring icon-as-data imports
  (lucide data package, not lucide-react components, or Tabler/Heroicons/Material Symbols/
  Phosphor/custom d strings), animating icon state transitions, or benchmarking morphicons in a
  local Bun checkout. Differentiate from motion-primitives (general React motion) and
  fluentui-emoji (emoji artwork assets). Triggers on: morphicons, MorphIcon, SVG icon morphing,
  guillermolg00/morphicons.
allowed-tools: Read Glob Grep Bash
compatibility: Node.js or Bun for package consumption and repo tests/builds; framework peers optional. Offline preflight runs in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/guillermolg00/morphicons
  upstream_commit: 8c3e3c7cd717b2381f8f35cf6c245afd80d8d7df
  pinned_at: "2026-12-23"
---

# Morphicons (`guillermolg00/morphicons`)

Source-pinned operator guide for `guillermolg00/morphicons` (`v2.0.2`, `MIT`, commit `8c3e3c7cd717b2381f8f35cf6c245afd80d8d7df`). Covers universal spring-physics SVG icon morphing with zero runtime dependencies and strict icon-as-data imports. Zero upstream library source code is vendored in `jeo-skills`.

## When to use this skill

- Morphing one SVG icon state into another (for example `Menu` to `X`, `Play` to `Pause`, outlined to filled heart) using spring physics.
- Selecting the right subpath export (`morphicons/react`, `vue`, `svelte`, `react-native`, `astro`, `element`, `dom`, or `adapters`).
- Fixing import mismatches where component wrappers (`lucide-react`) are passed instead of raw icon data (`lucide` `IconNode` arrays or SVG `d` strings).
- Running tests, typechecks, Biome lints, size-limit checks, or region benchmarks inside a local `morphicons` clone.
- **Sibling Routing**:
  - General React UI spring transitions, cards, and layout animations: `motion-primitives`
  - Animated React component collections: `magicui` and `react-bits`
  - Static Microsoft emoji artwork assets: `fluentui-emoji`
  - Keyframe animation timelines: `theatre-js`

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/morphicons` to verify pinned SHA-256 digests in `references/source.json`.

2. **Install the package and import icons as data**:
   - Install `morphicons` with the project's package manager (`npm install morphicons`, `pnpm add morphicons`, or `bun add morphicons`).
   - Pass **icon data** (`IconNode` from Lucide's format or an SVG `d` path string), never a React component wrapper. For Lucide, import icons from `lucide`, **not** `lucide-react`.

3. **Choose the narrowest subpath entrypoint**:
   - Framework components (optional peers): `morphicons/react`, `morphicons/vue`, `morphicons/svelte`, `morphicons/react-native`, `morphicons/astro`.
   - Plain HTML Web Component: `morphicons/element` (`<morph-icon>`).
   - Vanilla imperative DOM: `morphicons/dom` (`createMorph()`).
   - Custom targets & converters: `morphicons/adapters` (`svgToIcon`, `maskTarget`, `canvasTarget`).

4. **Preserve accessibility and reduced-motion behavior**:
   - Keep semantic button labels (`aria-label`) on icon-only toggles and ensure decorative morphed SVGs stay `aria-hidden="true"`.
   - Test state transitions under `prefers-reduced-motion: reduce` and confirm zero layout shift across swapped icon viewBoxes.

5. **Run contributor checks in a local checkout**:
   - Upstream uses Bun (`bun.lock`, `biome.json`, `tsdown.config.ts`). Run `bun test`, `bun run typecheck`, `bun run lint`, `bun run build`, and `bun run size`.

## Examples

- **React toggle using `lucide` icon data**:
  ```tsx
  import { MorphIcon } from "morphicons/react";
  import { Menu, X } from "lucide"; // data nodes, NOT lucide-react

  export function MenuToggle({ open }: { open: boolean }) {
    return <MorphIcon icon={open ? X : Menu} />;
  }
  ```
- **Verify a local `guillermolg00/morphicons` checkout**:
  ```bash
  python3 scripts/preflight.py --repo /abs/path/to/morphicons --json
  ```

## Best practices

- Keep `morphicons` focused on icon state morphs; do not wrap complex multi-layer illustrations in icon morph targets.
- Remember zero runtime dependencies (~7 KB gzip) and optional framework peers mean you only import the subpath your app uses.
- Double-check third-party icon set licenses (Lucide, Tabler, Heroicons, Material Symbols, Phosphor) alongside `morphicons`'s `MIT` license.

## References

- [references/upstream.md](references/upstream.md) — pinned commit metadata, subpath exports, icon-data rules, and repo scripts.
- [references/source.json](references/source.json) — SHA-256 digests and GitHub blob URLs for audited upstream files.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — authored routing, icon-data contract, and sibling-disambiguation eval scenarios.
