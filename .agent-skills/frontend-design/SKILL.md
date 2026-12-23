---
name: frontend-design
description: >
  Operate the dedicated anthropics/skills frontend-design guidance (skills/frontend-design,
  Apache-2.0) for distinctive, subject-grounded UI direction when building new web interfaces or
  reshaping existing ones. Use when setting palette, typography scale (<80ch measure, intentional
  font pairing), hero composition, restrained motion, and anti-AI-default calibration without
  falling into templated SaaS cards or generic palettes. Differentiate from official-agent-skills
  (whole anthropics/skills marketplace catalog and spec), design-taste-frontend (Leonxlnx
  taste-skill 3-dial ruleset), design-taste (madebymustafa genre packs), design-system (shared
  tokens and primitive governance), impeccable, and ui-ux-pro-max. Triggers on: frontend-design,
  anthropics/skills frontend-design, anti-template UI direction, studio frontend craft,
  intentional typography and palette.
allowed-tools: Read Glob Grep Bash
compatibility: Stack-neutral visual design guidance; no upstream installer or runtime required. Offline preflight runs in Python 3.10+.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/anthropics/skills
  upstream_commit: 719bc4d770751e89b8937629f83a2f87bcdef070
  upstream_subpath: skills/frontend-design
  pinned_at: "2026-12-23"
---

# Frontend Design (`anthropics/skills` — `skills/frontend-design`)

Source-pinned operator guide for the `skills/frontend-design` subpath of `anthropics/skills` (`Apache-2.0`, commit `719bc4d770751e89b8937629f83a2f87bcdef070`). Zero upstream markdown text is vendored into `jeo-skills`; this package distills the workflow, calibration rules, licensing terms, and sibling routing boundaries.

## When to use this skill

- Defining a distinctive, subject-specific visual direction before coding a landing page, web app view, marketing surface, or redesign.
- Calibrating typography, measure (`<80ch`), layout hierarchy, and hero composition so output does not fall back to generic AI defaults.
- Running a critique pass against the user's real brief and content to remove decorative chrome and templated structure.
- Consulting `skills/frontend-design/LICENSE.txt` (`Apache-2.0`) and root `THIRD_PARTY_NOTICES.md` before referencing or copying upstream skill files.
- **Sibling Routing**:
  - Whole `anthropics/skills` marketplace catalog, document skills, or Agent Skills spec: `official-agent-skills`
  - Three-dial anti-slop ruleset (`DESIGN_VARIANCE` / `MOTION_INTENSITY` / `VISUAL_DENSITY`) from `Leonxlnx/taste-skill`: `design-taste-frontend`
  - Genre-and-craft packs from `madebymustafa/design-taste`: `design-taste`
  - Shared tokens, themes, and component primitive governance: `design-system`
  - Curated palette and style lookup tables: `ui-ux-pro-max`
  - Design-review / polish passes and effect recipes: `impeccable` and `web-design`
  - Local-first multi-format prototype workspaces: `open-design` and `superdesign`

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/skills` when checking a local clone against the pinned SHA-256 digests in `references/source.json`.

2. **Ground the design in the actual subject matter**:
   - Identify the concrete subject, audience, and primary job before proposing palette, type, or layout. If the brief leaves these blank, propose one explicit direction and confirm with the user.
   - Replace generic placeholder strings with authentic domain copy so hierarchy and spacing reflect real content length.

3. **Set deliberate typography, hero, and structural choices**:
   - Open the hero with the most characteristic artifact from the subject's world (headline, product demo, photography, animation, or interactive moment) rather than defaulting to a big stat plus gradient accent.
   - Pair one typeface family or two clearly distinct families with intentional scale, weight, and line-height. Keep body line length under `80ch` (slightly longer for serifs with extra line-height).
   - Avoid default typographic tells: coloring or italicizing a single word inside a headline, unnecessary all-caps labels, and decorative eyebrows or `01 / 02 / 03` markers on non-sequential items.
   - Let borders, dividers, and outlines encode real information hierarchy instead of wrapping everything in identical rounded cards.

4. **Restrain motion to purposeful moments**:
   - Limit non-user-triggered motion to a single orchestrated opening sequence or reveal rather than applying identical fade-and-slide entrances and hover lifts across every section.
   - Use responsive state motion (open, expand, confirm) where it clarifies what changed, and honor `prefers-reduced-motion`.

5. **Run the anti-AI-default calibration review**:
   - Audit outputs against the five common generated-design defaults: (a) warm cream background (`#F4F1EA`) + high-contrast serif + terracotta accent (`#D97757`), (b) near-black + single acid-green or vermilion accent, (c) broadsheet hairline grids with zero radius everywhere, (d) identical rounded SaaS cards with soft `rgba(0,0,0,.1)` shadows and decorative gradient washes, and (e) template chrome (tracked ALL-CAPS eyebrows, middle-dot meta strings, spaced em-dash labels, tinted near-black `#0B0B0B`/`#111`, monospace micro-labels, appended `→` arrows).
   - Remember that the user's explicit brief always wins: keep any trait the brief specifically asks for, and spend unconstrained freedom deliberately.

6. **Verify subpath license and attribution before copying upstream**:
   - Confirm `skills/frontend-design/LICENSE.txt` (`Apache-2.0`) and preserve root `THIRD_PARTY_NOTICES.md` when redistributing anything directly from `anthropics/skills`.

## Examples

- **Verify a local `anthropics/skills` checkout against the pinned digests**:
  ```bash
  python3 scripts/preflight.py --repo /abs/path/to/skills --json
  ```
- **Sparse-inspect only `skills/frontend-design` without pulling all 19 reference skills**:
  ```bash
  git clone --filter=blob:none --no-checkout --sparse https://github.com/anthropics/skills.git
  git -C skills checkout 719bc4d770751e89b8937629f83a2f87bcdef070
  git -C skills sparse-checkout set skills/frontend-design
  ```

## Best practices

- Treat the brief's stated brand, palette, and layout constraints as authoritative over any anti-default heuristic.
- Keep `official-agent-skills` for marketplace plugin management (`document-skills` / `example-skills`) and use `frontend-design` strictly for UI direction and critique.
- Do not mix upstream `frontend-design` guidance with conflicting dial presets from `design-taste-frontend` without deciding which framework leads the pass.
- Re-check `skills/frontend-design/LICENSE.txt` and `THIRD_PARTY_NOTICES.md` before updating the pinned commit.

## References

- [references/upstream.md](references/upstream.md) — pinned commit metadata, subpath scope, licensing notes, and sibling routing matrix.
- [references/source.json](references/source.json) — SHA-256 digests and GitHub blob URLs for audited upstream files.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — authored routing, calibration, and license-boundary eval scenarios.
