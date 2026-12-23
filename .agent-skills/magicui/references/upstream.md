# Upstream Provenance: `magicuidesign/magicui`

- **Repository**: <https://github.com/magicuidesign/magicui>
- **Homepage / Docs**: <https://magicui.design/docs>
- **Branch**: `main`
- **Pinned Commit**: `137127801e6eae71132d01ab01d915aa0e68e9ad` (`2026-12-22T23:54:00Z`)
- **Pinned At**: `2026-12-23`
- **Verified License**: `MIT` (`LICENSE.md`)

## Distribution Surfaces

- **shadcn Registry**: `@magicui` -> `https://magicui.design/r/{name}.json` (`registry.json` catalog audited)
- **MCP Server**: <https://magicui.design/docs/mcp>
- **Agent Skill**: `skills/magic-ui/SKILL.md` (recommends local `shadcn` or pinned `shadcn@4.24.1`)
- **LLM Index**: <https://magicui.design/llms.txt>

## Contributor Environment (`CONTRIBUTING.md` & `package.json`)

- Node 22 (`.nvmrc`) and pnpm 9 (`preinstall` enforces `only-allow pnpm`).
- Key scripts: `pnpm dev`, `pnpm build:registry`, `pnpm registry-deps:check`, `pnpm check` (`lint`, `typecheck`, `format:check`, `registry-deps:check`).
- Accessibility conventions in `AGENTS.md` follow Ultracite/Biome rules (explicit button types, ARIA validity, keyboard/focus parity, SVG `<title>` elements).

## Tier & Security Notes

- Open-source components and docs inside this repository are `MIT`. Separate commercial Magic UI Pro templates are outside this repository and require separate licensing.
- Zero LeaderboardCoup IOCs, zero hidden Unicode controls, zero native binaries detected during GitHub API audit on `2026-12-23`.
- Zero upstream component source code is vendored in `jeo-skills`.

## Sibling Routing

- Base accessible primitives -> `shadcn-ui`
- jsrepo animated components (`MIT + Commons Clause`) -> `react-bits`
- Framer Motion UI primitives -> `motion-primitives`
- Scroll-driven landing pages -> `scroll-craft`
- Three.js Community components -> `threeui`
