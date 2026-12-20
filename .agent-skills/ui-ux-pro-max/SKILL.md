---
name: ui-ux-pro-max
description: >
  Operate nextlevelbuilder/ui-ux-pro-max-skill (MIT), the local CSV/BM25 UI/UX design-intelligence engine (80 searchable styles / 51 active, 194 product palettes and reasoning profiles, 74 font pairings, 141 UX guidelines, 105 icons, 20 GSAP presets, 25 chart types, 23 stacks) installed via ui-ux-pro-max-cli (uipro) and queried with Python 3 search.py (--design-system, --persist, --tokens dtcg/css, --preview, --variance/--motion/--density, --rtl, --stack). Use when generating persisted MASTER.md design systems, DTCG/CSS tokens, or multi-stack UI recommendations from the upstream BM25 database. Route 24 named design moves and 62-rule AI-slop detection to impeccable, cross-product token governance to design-system, MengTo visual/WebGL recipes to web-design, and walkable WebGL/Three.js 3D scene modeling to 3dviz-pro-max. Triggers on: ui-ux-pro-max, uipro, ui-ux-pro-max-cli, search.py --design-system, MASTER.md design system.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream runs locally via Python 3.x (zero pip deps for search.py/design_system.py) and optional Node/npm ui-ux-pro-max-cli (uipro).
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/nextlevelbuilder/ui-ux-pro-max-skill
  upstream_commit: 8509e35047841af7ea840330e6b583047bdbb724
  pinned_at: "2026-12-20"
---
# UI/UX Pro Max (`nextlevelbuilder/ui-ux-pro-max-skill`)

Source-pinned operator guide for `nextlevelbuilder/ui-ux-pro-max-skill` (`MIT`, plugin `v2.15.0`, CLI `ui-ux-pro-max-cli@2.5.0`), providing verified workflows, collision safety, scope boundaries, and offline manifest preflight checks.

## When to use this skill

- Generating a persisted `MASTER.md` (+ optional `pages/<page>.md` override) design system, DTCG or CSS token export, or standalone `preview.html` from the upstream BM25 CSV database.
- Querying stack-specific UI/UX guidance across web, mobile, and desktop frameworks (23 stacks), `--domain` rules, `--rtl` compatibility, or `--variance` / `--motion` / `--density` design dials.
- Installing, auditing, or upgrading `ui-ux-pro-max-cli` (`uipro`) safely without overwriting `jeo-skills` symlinks.
- **License & Boundary**: `MIT` Basic open-source repository © 2024 Next Level Builder; the separate paid Premium tier at `uupm.cc` is excluded. Zero upstream source code, CSV datasets, or binaries are vendored in `jeo-skills`.
- **Catalog Routing**: Route 24 named design moves, scored critique, and 62-rule AI-slop detection to `impeccable`; cross-product token/primitive API governance to `design-system`; MengTo visual/motion/WebGL recipe lookup to `web-design`; and walkable WebGL/Three.js 3D scene modeling to `3dviz-pro-max`.

## Instructions

1. **Run offline preflight first**: execute `python3 scripts/preflight.py --json` (add `--repo /abs/nonsymlink/path` to verify a local upstream checkout against the 8 pinned SHA-256 digests in `references/source.json`).
2. **Use `ui-ux-pro-max-cli` (`uipro`) and avoid global symlink collisions**: install the maintained package `ui-ux-pro-max-cli` (never stale `uipro-cli`). Prefer **project-local** runs (`uipro init --ai <host> --dry-run` before writing) or an isolated source checkout rather than `uipro init --global`, because `--global` (`--ai universal`, `--ai antigravity`, or `--ai claude`) collides with `jeo-skills`'s shared-root symlink at `~/.agents/skills/ui-ux-pro-max/`.
3. **Query `--design-system` first, then refine by domain or stack**: run `python3 <upstream>/scripts/search.py "<product/style query>" --design-system -p "<Project Name>"`, optionally adding `--variance`/`--motion`/`--density` (1–10), `--tokens dtcg` or `--tokens css`, `--persist --output-dir "<project-root>" [--page "<page>"]`, or `--preview`. Follow up with `--domain <style|color|typography|ux|chart|landing|product|google-fonts|icons|gsap|react|web>` (or `--rtl=full|partial` only with `--domain style` or `product`) and `--stack <stack>`.
4. **Keep GitHub credentials safe**: if hitting GitHub API rate limits during `uipro` commands, export a no-scope PAT in `UI_PRO_MAX_GITHUB_TOKEN` instead of passing `--token` inline or relying on a broad CI `GITHUB_TOKEN`; never commit tokens or generated private previews.
5. **Respect neighbor boundaries**: hand off scored critique / 24 named design moves / 62-rule AI-slop detection to `impeccable`, cross-product token/primitive API governance to `design-system`, MengTo visual/motion/WebGL recipe lookup to `web-design`, and walkable 3D WebGL/Three.js scene modeling to `3dviz-pro-max`.
6. **Gate side effects with explicit user confirmation**: obtain approval before running `npm install -g ui-ux-pro-max-cli`, `uipro init` / `uipro update` / `uipro uninstall`, `--force` overwrites, repository clones, or `--persist` file writes into user repositories.

## References

- Pinned upstream summary, data counts, and boundaries: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
