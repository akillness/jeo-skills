---
name: web-design
description: >-
  Route web design, motion, WebGL, and visual-styling requests into the narrowest matching
  sub-skill of the 79-skill MengTo/Skills web-design family — Style/Design-System Packs,
  Full-Site Quality & Direction, Motion & Scroll Systems, WebGL/3D Backgrounds & Shaders,
  Library Embeds & Integrations, Component & State Effects, and CSS Technique Primitives —
  or ground builds in Apple HIG, Material Design 3, Fluent 2, and IBM Carbon via DESIGN.md
  tokens and a desktop/tablet/mobile render-audit loop. Use when picking and fetching the right
  visual recipe for a marketing site, landing page, portfolio, or dashboard shell, then combining
  layers in direction → layout → background → motion → component-state → polish order. Triggers on:
  web design, landing page, awwwards, GSAP, Lenis, scroll animation, WebGL background, shader,
  glass UI, dark mode design system, editorial layout, cursor trail, progressive blur, gradient
  border, three.js background, vanta, globe.gl, unicorn studio, marketing site polish.
allowed-tools: Bash Read Write Edit Glob Grep WebFetch
compatibility: >-
  Best for browser front-ends (HTML/CSS/Tailwind/React/Next.js) building or upgrading web UIs
  grounded in Apple HIG, Material Design 3, Fluent 2, or IBM Carbon with DESIGN.md tokens and
  localhost multi-viewport verification, or choosing and fetching MengTo/Skills visual recipes.
  Offline preflight runs in Python 3.10+. Route cross-product token governance, accessibility
  audits, deep responsive strategy, and gameplay 3D out.
license: MIT
metadata:
  version: "2.0"
  source: https://github.com/MengTo/Skills/tree/main/agent-skills/web-design
---

# Web Design

Ground web UI work in **quantified design specifications and live multi-viewport verification**, and route specialized visual/motion/WebGL tasks into the narrowest recipe from the 79-skill `MengTo/Skills` family.

Use two complementary tracks:

- **Track A — Enterprise Spec-First & Closed-Loop Visual Audit**: Choose a primary enterprise foundation (Apple HIG, Google Material Design 3, Microsoft Fluent 2, or IBM Carbon), encode all decisions into `DESIGN.md` + Design Tokens before editing UI code, and verify the live localhost render across desktop (`1440×900`), tablet (`768×1024`), and mobile (`390×844`) until zero visual or DOM defects remain.
- **Track B — 79-Skill Visual Recipe Routing**: Classify stylistic, motion, WebGL/3D, library-embed, component-state, and CSS primitive requests into the seven upstream [MengTo/Skills · agent-skills/web-design](https://github.com/MengTo/Skills/tree/main/agent-skills/web-design) families and fetch only the narrowest matching sub-skill.

## When to use this skill

- Build or refactor web UIs using HIG, M3, Fluent 2, or Carbon
- Enforce `DESIGN.md` and CSS/JSON Design Tokens before edits
- Run localhost 3-viewport render, audit, and auto-fix loops
- Pick one narrowest `MengTo/Skills` visual, motion, or WebGL recipe
- Sequence multi-layer styling safely without conflicting packs

## 4-System Enterprise Decision Matrix

Pick **one primary foundation** for grid structure, spacing multiples, density, and breakpoints before writing UI code. Customize brand color accents, typeface voice, and corner softness inside `DESIGN.md` tokens, but never mix incompatible grids (such as 12-column Fluent panels next to 16-column Carbon panels) on the same shell.

| Primary System | Product Positioning & Users | Platform / Stack Fit | Density & Typography Anchor | Grid, Spacing & Touch Floor |
| --- | --- | --- | --- | --- |
| **Apple HIG** | Consumer apps, editorial tools, calm productivity, macOS/iOS-aligned web | Web apps matching Apple craft, SwiftUI-companion web, serene marketing | Spacious; Dynamic Type (`17pt` body baseline, dynamic optical sizes, looser small-text tracking) | Safe-area-aware stacks, 4pt/8pt rhythm, `44×44pt` touch target (`60×60pt` spatial) |
| **Google Material Design 3** | Cross-platform consumer/SaaS web, mobile-first workflows, adaptive tools | Responsive React/Angular/Flutter web with mobile parity | Balanced; `Body Large` `16sp` / `Body Medium` `14sp` / `Label Large` `14sp` | 4dp/8dp grid, 5 Breakpoints (`<600` to `>=1600dp`), canonical List-Detail / Supporting Pane / Feed, expanded nav rail, `48×48dp` target |
| **Microsoft Fluent 2** | Enterprise productivity suites, collaborative workspaces, office/admin tools | React/Fluent UI, M365/Azure/Windows-adjacent web apps | Balanced-dense; `Body 1` `14px/20px`, `Caption 1` `12px/16px` | `4px` base ramp (`0..56`), 12-col grid, 6 size classes (`320`–`1920px`), `44×44` iOS/web & `48×48` Android targets, `shadow2`–`shadow64` |
| **IBM Carbon** | Complex B2B consoles, observability/analytics dashboards, data-heavy tables | Enterprise React consoles, telemetry/billing portals, dense forms | High-density; Productive (`-01`, `14px` fixed) vs Expressive (`-02`, `16px` fluid) | `8px` mini-unit 2x Grid (`4/8/16` cols, `32px` gutter, `320/672/1056/1312/1584px`), `$spacing-01`–`$spacing-13` |

Full verified numeric tables, elevation/state rules, and official doc links: [references/enterprise-design-systems.md](references/enterprise-design-systems.md).

## Design Spec First (DESIGN.md + Design Tokens)

Before building or modifying any UI file, inspect the project with the offline read-only preflight:

```bash
python3 scripts/preflight.py --json --project /abs/path/to/project
```

- **Inspect individual preflight checks before editing**:
  - When `project:design_md` and `project:design_tokens` are `present`, read them completely before editing components; prohibit raw hex values, off-scale pixel gaps, and ad-hoc radii in component markup.
  - Only author or repair the check(s) reported `missing`, `incomplete`, or `invalid` — never overwrite existing valid `DESIGN.md` or token files.
  - `project:responsive_viewport` emits a warning separately (it never blocks `project_ready` when specs and tokens are valid); Next.js App Router layouts (`app/layout.{tsx,ts,jsx,js}`, `src/app/layout.{tsx,ts,jsx,js}`) inject `<meta name="viewport">` automatically.
- **When authoring tokens from scratch**, unify all eight namespaces:
  - `--font-*` (sans/mono stacks, scale sizes, line heights, weights, `45–75ch` measure)
  - `--color-*` (light & dark semantic roles; WCAG `>= 4.5:1` text, `>= 3:1` UI/large text)
  - `--space-*` (strict `4px`/`8px` rhythm; optional `2px` micro-step)
  - `--grid-*` (columns, gutter, outer margins, max width)
  - `--radius-*` (`none`, `sm`, `md`, `lg`, `xl`, `full`)
  - `--shadow-*` (or flat tonal layers / hairline strokes)
  - `--size-*` (`--size-touch-min`, control heights, icon sizes)
  - Responsive breakpoints (`320px` floor, `390px`, `600px`/`672px`, `768px`, `1056px`/`1200px`, `1440px`)

Reusable `DESIGN.md` template, light/dark `tokens.css`, and DTCG-friendly `tokens.json` blueprint: [references/design-tokens-blueprint.md](references/design-tokens-blueprint.md).

## Closed-Loop Visual Verification

Never stop at theory or unrendered markup. After implementing or editing UI:

1. Serve the project locally (`http://localhost:<port>` or `http://127.0.0.1:<port>` only — never authenticated production apps or real secrets).
2. Capture **all three mandatory viewports** via `playwright`, `browser-harness`, or `agent-browser`:
   - **Desktop**: `1440×900`
   - **Tablet**: `768×1024`
   - **Mobile**: `390×844`
   (Optional extras: `320×568` WCAG Reflow check and `prefers-color-scheme: dark` pass.)
3. Run both quantitative DOM checks and screenshot review:
   - Zero horizontal overflow (`document.documentElement.scrollWidth <= document.documentElement.clientWidth` and `<=` requested viewport width — never compare against `window.innerWidth`, which expands under Playwright `is_mobile: true` emulation and masks overflow)
   - Alignment & grid fidelity (edges, baselines, sibling card symmetry)
   - Whitespace rhythm (obeys `DESIGN.md` 4px/8px tokens; no cramped controls or voids)
   - Visual hierarchy & typography (clear scale progression, zero clipping or overlapping text)
   - Media & sticky clearance (all images loaded with `naturalWidth > 0`; sticky chrome never hides headings or focused inputs)
   - Contrast, touch targets (`>= 44×44px` HIG / `>= 48×48px` M3), visible `:focus-visible` ring, zero `console.error`/`pageerror`
4. Proactively auto-fix every defect in tokens or layout rules, then re-capture **all affected viewports** and re-verify until zero defects remain. Store scratch screenshots outside the repo tree (e.g., `/tmp/visual-audit-*`) and remove them before committing.

Step-by-step checklist, DOM probe snippet, exit criteria, and escalation thresholds: [references/visual-verification-loop.md](references/visual-verification-loop.md).

## The seven MengTo/Skills visual-recipe families

| Family | Count | Route here when the request is about |
| --- | --- | --- |
| Style/Design-System Packs | 23 | A whole brand or site aesthetic — background, hero, nav, cards, and type together ("dark glass dashboard", "clean beige SaaS", "bright-green technical system") |
| Full-Site Quality & Direction | 10 | A page/site-level brief or a bar to clear ("Awwwards-quality", pricing page, enterprise AI product page, service booking site) |
| Motion & Scroll Systems | 10 | Scroll behavior, reveal timing, pinning, choreography, scroll progress |
| WebGL/3D Backgrounds & Shaders | 8 | A real-time rendered background or hero object not tied to one named package (grid, laser, particle field, faceted 3D object) |
| Library Embeds & Integrations | 10 | A named third-party library or package — GSAP, Three.js, Tailwind, Matter.js, globe.gl, cobe, Vanta.js, Unicorn Studio, Shaders |
| Component & State Effects | 4 | One component's interactive states — hover, loading, focus, selected, pressed |
| CSS Technique Primitives | 14 | A single small reusable CSS/SVG technique or decorative detail (gradient border, alpha mask, progressive blur, corner cuts, shadows, icons) |

Full 79-row table: [references/skill-catalog.md](references/skill-catalog.md). Selection, narrowest-match, and combining rules: [references/family-routing.md](references/family-routing.md).

## Instructions

1. Run `preflight.py --json --project <dir>`; enforce `DESIGN.md` + tokens.
2. Select HIG, M3, Fluent 2, or Carbon — or one narrowest MengTo recipe.
3. Fetch missing MengTo recipes via `scripts/fetch-upstream-skills.sh`.
4. Layer UI: direction → layout → background → motion → states → polish.
5. Render localhost; capture `1440×900`, `768×1024`, `390×844` viewports.
6. Audit (`scrollWidth <= clientWidth`), auto-fix, re-verify to 0 defects.

```bash
# Check bundle integrity and project DESIGN.md/tokens readiness (strictly offline, read-only)
python3 scripts/preflight.py --json --project /abs/path/to/project

# Check or fetch upstream MengTo/Skills web-design sub-skills
ls "${SKILLS_ROOT:-$HOME/.agents/skills}" | grep -x "<matched-skill-name>" || echo "not installed"
scripts/fetch-upstream-skills.sh --list
scripts/fetch-upstream-skills.sh --skill gsap --skill animation-on-scroll
```

## Cross-routing & route-outs

- **Multi-product token governance, shared primitive APIs, and cross-app consistency** → route to `design-system`
- **Stitch MCP `.stitch/DESIGN.md` workflows or Impeccable CLI / 62-rule detector** → route to `stitch-skills` (`design-md`) or `impeccable`
- **Bespoke anti-template art direction or local BM25 `MASTER.md` database lookup** → route to `frontend-design` or `ui-ux-pro-max`
- **Deep breakpoint/container-query strategy after repeated reflow failures** → route to `responsive-design`
- **WCAG conformance, screen-reader/ARIA behavior, and keyboard/focus audits** → route to `web-accessibility`
- **Formal AI-design cliché critique or taste-dial anti-slop rulesets** → route to `audit-ai-design-slop` (expanded skill under `mengto-game-skills`) or `design-taste-frontend`
- **Standards-based HTML/CSS/JS platform APIs & Core Web Vitals** → route to `modern-web-guidance`
- **Browser capture execution during visual audits** → delegate to `playwright`, `browser-harness`, `agent-browser`, or `stitched-full-page-capture`
- **Ready-made animated React components, React render performance, interactive gameplay 3D, or 2D sprites** → route to `react-bits`, `react-best-practices`, `web-game-development`, or `perfectpixel`

Full boundary statements: [references/route-outs.md](references/route-outs.md).

## Examples

**"Build a dense B2B cloud observability console with filter toolbars, KPI rows, and multi-column alert tables."**
→ Track A: Select **IBM Carbon** (`16`-column 2x Grid, `32px` gutter or narrow mode, Productive `-01` `14px` body with fixed headings, Gray 10 / Gray 90 layer tokens). Run `scripts/preflight.py`, write `DESIGN.md` + `tokens.css`/`tokens.json` first, implement components with tokens only, then capture and audit Desktop `1440×900`, Tablet `768×1024`, and Mobile `390×844` on localhost and auto-fix any overflow or clipping.

**"Make our landing page feel like an Awwwards site — dark, glassy, with a laser background and scroll reveals."**
→ Track B: Combine `build-awwwards-quality-sites` (direction) → `dark-glass-clean-layout` (style pack) → `webgl-laser` (background) → `animation-on-scroll` (motion) in strict order, then run the closed-loop 3-viewport localhost render audit.

**"Add a fade at the bottom of this hero image."**
→ Track B: Single CSS Technique Primitive `css-alpha-masking`. Do not pull in a style pack or scroll system.

**"Set up Vanta.js on our Next.js hero and make sure it cleans up on route change."**
→ Track B: Library Embeds & Integrations, `vantajs` (lifecycle cleanup, not aesthetic selection).

**"Our buttons, inputs, and cards drift across three different apps."**
→ Route out to `design-system` for cross-product token governance.

## Best practices

1. **Never edit UI before reading `DESIGN.md` and tokens** — enforce the spec-first gate so spacing, typography, and colors remain systematic.
2. **Commit to one primary enterprise grid per shell** — customize brand voice through tokens rather than mixing conflicting column frameworks.
3. **Always close the loop on localhost** — code is incomplete until Desktop (`1440×900`), Tablet (`768×1024`), and Mobile (`390×844`) renders pass DOM + visual checks with zero defects.
4. **Keep capture hygienic and local-only** — inspect only `localhost`/`127.0.0.1` with synthetic data; never capture real credentials or commit scratch screenshots.
5. **Pick one narrowest MengTo sub-skill before coding** — combine across families only when layers genuinely differ, and always honor direction → layout → background → motion → component states → polish order.
6. **Route out cleanly** — token governance, accessibility conformance, deep reflow strategy, AI-slop critique, and browser driving belong to their dedicated sibling skills.

## References

- [references/enterprise-design-systems.md](references/enterprise-design-systems.md) — verified comparison matrix & concrete specs for Apple HIG, Material Design 3, Fluent 2, and IBM Carbon
- [references/design-tokens-blueprint.md](references/design-tokens-blueprint.md) — `DESIGN.md` contract template, light/dark `tokens.css`, and DTCG-friendly `tokens.json`
- [references/visual-verification-loop.md](references/visual-verification-loop.md) — 7-stage localhost render, 3-viewport capture, DOM/visual audit checklist, auto-fix criteria, and guardrails
- [references/skill-catalog.md](references/skill-catalog.md) — all 79 `MengTo/Skills` web-design sub-skills grouped by family
- [references/family-routing.md](references/family-routing.md) — family choice, narrowest-match, combining, and ordering rules
- [references/route-outs.md](references/route-outs.md) — boundaries against sibling skills and browser capture tools
- [scripts/preflight.py](scripts/preflight.py) — offline read-only bundle and project spec/token readiness validator
- [scripts/fetch-upstream-skills.sh](scripts/fetch-upstream-skills.sh) — sparse-checkout fetcher for upstream `MengTo/Skills` sub-skills
- Upstream recipe family: [MengTo/Skills · agent-skills/web-design](https://github.com/MengTo/Skills/tree/main/agent-skills/web-design)
- Official enterprise specs:
  - [Apple Human Interface Guidelines — Layout](https://developer.apple.com/design/human-interface-guidelines/layout)
  - [Google Material Design 3 — Canonical Layouts](https://m3.material.io/foundations/layout/canonical-layouts)
  - [Microsoft Fluent 2 — Layout](https://fluent2.microsoft.design/layout)
  - [IBM Carbon Design System — Spacing Overview](https://carbondesignsystem.com/building-blocks/foundations/spacing/overview)
