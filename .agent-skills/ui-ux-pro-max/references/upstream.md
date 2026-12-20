# UI/UX Pro Max Upstream Reference

- **Repository**: <https://github.com/nextlevelbuilder/ui-ux-pro-max-skill>
- **Pinned Commit**: `8509e35047841af7ea840330e6b583047bdbb724` (`2026-12-20`, plugin `v2.15.0`, CLI `ui-ux-pro-max-cli@2.5.0`)
- **License**: `MIT` (Copyright (c) 2024 Next Level Builder; open-source Basic version only — separate commercial Premium tier at `uupm.cc` is excluded)
- **Primary Interface**: `hybrid`

## Installation & Collision Safety

- **Maintained npm CLI**: `npm install -g ui-ux-pro-max-cli` (installs the `uipro` binary). Do **not** use the stale `uipro-cli` package.
- **Project-local installs first**: preview with `uipro init --ai <host> --dry-run` before writing. Avoid `uipro init --global` (`--ai universal`, `--ai antigravity`, or `--ai claude`) on hosts managed by `jeo-skills`, because global init writes directly into `~/.agents/skills/ui-ux-pro-max/` and collides with the shared-root symlink layout.
- **GitHub rate-limit auth**: prefer a no-scope PAT stored in `UI_PRO_MAX_GITHUB_TOKEN` over inline `--token` flags (which leak into shell history) or broad `GITHUB_TOKEN` values in CI.
- **Zero vendoring**: `jeo-skills` stores only this operator skill, its pinned SHA-256 digests (`references/source.json`), and the offline `scripts/preflight.py` checker — zero upstream CSV datasets, Python scripts, or CLI binaries are vendored.

## Data & Search Engine Architecture

Counts from pinned `.claude/skills/ui-ux-pro-max/data/catalog-summary.json`:

- **Styles**: `80` searchable (`51` active, `29` supplemental, `9` deprecated; `89` total)
- **Products / Palettes / Reasoning Profiles**: `194` each (1:1 aligned industry rules with anti-patterns)
- **Typography**: `74` curated font pairings across `1934` Google Fonts
- **Icons & Motion**: `105` curated icons (`1512` upstream Phosphor icons), `20` GSAP motion presets
- **Data Visualization & UX**: `25` chart types, `141` UX guidelines (resilient text wrapping, compact chips/badges, IME-safe shortcuts, form-error handling, map accessibility)
- **Stacks**: `23` stacks (`1346` stack guidelines): React, Next.js, Astro, Vue, Nuxt.js, Nuxt UI, Svelte, HTML+Tailwind, shadcn/ui, Angular, Laravel, Three.js, SwiftUI, React Native, Flutter, Jetpack Compose, JavaFX, WPF, WinUI, Avalonia, Uno Platform, UWP, and PySide6/Qt.

### Key `search.py` Workflows (Python 3 stdlib, zero pip dependencies)

- **Design system generation**: `python3 <upstream>/scripts/search.py "<query>" --design-system -p "<Project Name>" [-f markdown]`
- **Design dials (1–10, with `--design-system`)**: `--variance`, `--motion`, `--density`
- **Token export (with `--design-system`)**: `--tokens dtcg` or `--tokens css`
- **Persistence (Master + Overrides)**: `--persist --output-dir "<project-root>" [--page "<page>"]` writes `design-system/<slug>/MASTER.md` and optional `pages/<page>.md`
- **Self-contained preview**: `--preview` (with `--design-system`; supports `--lang` and `--direction rtl|ltr`)
- **Domain search**: `--domain <style|color|typography|ux|chart|landing|product|google-fonts|icons|gsap|react|web>`
- **RTL filtering**: `--rtl[=full|partial|caveats]` (accepted only with `--domain style` or `--domain product`; rejected with `--design-system` and `--stack`)
- **Version-aware stack guidance**: `--stack <stack>` (queries without an older major return active guidance; explicit legacy majors return curated legacy rows only)

## Catalog Boundaries

| Skill | Primary Role | Hand Off From `ui-ux-pro-max` When |
|---|---|---|
| `ui-ux-pro-max` | Local CSV/BM25 design-intelligence engine (`search.py`, `MASTER.md`, DTCG/CSS tokens, 23 stacks) | Stay here for `uipro` CLI, BM25 dataset queries, and `MASTER.md` generation |
| `impeccable` | 24 named design moves, scored critique, 62-rule AI-slop detector (`PRODUCT.md`/`DESIGN.md`) | Running `/impeccable` moves, detector triage, or scored critique/audit |
| `design-system` | Cross-product token governance, primitive/slot/variant APIs, system handoff packets | Setting organization-wide token policy or shared component API ownership |
| `web-design` | Router over 79 MengTo/Skills visual, motion, CSS, and WebGL recipes | Picking/fetching a single visual effect, scroll system, or CSS primitive recipe |
| `3dviz-pro-max` | Interactive walkable WebGL/Three.js 3D scenes from conceptual briefs | Modeling 3D geometry, lighting rigs, Blender handoffs, or spatial walkthroughs |
