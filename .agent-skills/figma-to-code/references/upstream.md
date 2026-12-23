# Upstream Provenance: `bernaferrari/FigmaToCode`

- **Repository**: <https://github.com/bernaferrari/FigmaToCode>
- **Figma Plugin**: <https://www.figma.com/community/plugin/842128343887142055>
- **Branch**: `main`
- **Pinned Commit**: `d279a7149cc305da2b8fad8072b7a230068a0395` (`2026-12-16T20:12:54Z`)
- **Pinned At**: `2026-12-23`
- **Verified License**: **`GPL-3.0-only`** strict copyleft (root `LICENSE`, `packages/cli/package.json`, `packages/core/package.json`)

## Strict Copyleft Boundary

- Zero upstream source code is vendored in `jeo-skills`.
- Embedding or linking `@figma-to-code/core` triggers GPL-3.0 obligations. Use the Figma plugin or standalone CLI as an external converter tool rather than bundling GPL-3.0 packages into proprietary codebases.

## CLI / SDK / MCP Contract (`apps/web/public/agents/guide.md`)

- Runtime: Node 24, pnpm 11 (`pnpm install && pnpm --filter @figma-to-code/core build`).
- CLI (`node packages/cli/src/cli.js`): `capabilities`, `inspect`, `tokens`, `convert --target <target> --json`, `docs responsive`, `assets "$FIGMA_FRAME_URL"`.
- MCP tools: `get_capabilities`, `inspect_design`, `extract_tokens`, `convert_design`, `export_assets`.
- Output targets: HTML, React (JSX), Svelte, styled-components, Tailwind CSS v3/v4, Flutter, SwiftUI, Jetpack Compose.

## Known Limits (`KNOWN_GAPS.md`)

- Conversion capped at **4,000 layers**; preview & palette skipped above **1,200 layers**.
- REST exports use image placeholders and may differ on text/variables/vectors/grids.
- Tailwind v4 `--spacing` override (`settings.tailwindSpacing`) defaults to `0.25rem` when blank.
- Visual inputs omit semantic heading levels, ARIA roles, alt text, keyboard behavior, and complete RTL mirroring — review manually during integration.

## Security Notes

- Audited via GitHub API on `2026-12-23`; zero IOCs, zero Unicode tag/BiDi characters, zero native binaries.
- Treat Figma layer text and generated code as untrusted data; keep `FIGMA_TOKEN` in local process env only and never commit signed temporary asset URLs.

## Sibling Routing

- AI prototypes/decks without Figma -> `open-design`
- Google Stitch workflows -> `stitch-skills`
- Visual craft & typography -> `frontend-design`
- Token architecture -> `design-system`
