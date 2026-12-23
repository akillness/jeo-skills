# Upstream Provenance: `anthropics/skills` (`skills/frontend-design`)

- **Repository**: <https://github.com/anthropics/skills>
- **Subpath**: `skills/frontend-design`
- **Branch**: `main`
- **Pinned Commit**: `719bc4d770751e89b8937629f83a2f87bcdef070` (`2026-12-22T19:49:57Z`)
- **Pinned At**: `2026-12-23`
- **Verified License**: `Apache-2.0` (`skills/frontend-design/LICENSE.txt`) + root `THIRD_PARTY_NOTICES.md`

## Scope and Relationship to `official-agent-skills`

- `official-agent-skills` pins the whole `anthropics/skills` repository (`e4bb5d960d87126ff3b3a8af1a104b7db67560ba`, 3 commits behind this pin) for marketplace plugins, document skills, and the Agent Skills spec.
- `frontend-design` focuses solely on the `skills/frontend-design` visual direction and anti-default critique skill. It uses the folder name `frontend-design` (matching upstream and avoiding the reserved word `anthropic` in folder names). No local `~/.agents/skills/frontend-design` collision existed when audited on `2026-12-23`.

## Security & Inspection Notes

- Inspected via GitHub API on `2026-12-23` without executing upstream scripts.
- Zero LeaderboardCoup IOCs, zero hidden Unicode tag/BiDi characters, zero native binaries inside `skills/frontend-design`.
- Zero upstream markdown text is vendored verbatim; `SKILL.md` provides original operator guidance and pointers to pinned upstream blobs.

## Key Upstream Principles Covered

1. Ground palette, typography, and layout in the brief's real subject matter and copy.
2. Lead the hero with the subject's most characteristic artifact instead of default big-stat plus gradient treatments.
3. Intentional typeface pairing, `<80ch` measure, restrained structural markers (no decorative `01/02/03` on non-sequences), and no single-word headline accenting.
4. One orchestrated entrance or purposeful action-response motion rather than scattered fade-and-slide animations.
5. Explicit calibration against five AI-default aesthetic clusters (`#F4F1EA`+`#D97757`, acid-green-on-black, broadsheet zero-radius grids, identical rounded SaaS cards, template chrome), with the explicit brief always taking precedence.

## Sibling Routing

- Marketplace / spec / document skills -> `official-agent-skills`
- Three-dial anti-slop ruleset (`Leonxlnx/taste-skill`) -> `design-taste-frontend`
- Genre packs (`madebymustafa/design-taste`) -> `design-taste`
- Tokens & primitive API governance -> `design-system`
- Palette/style tables -> `ui-ux-pro-max`
- Design polish & effect recipes -> `impeccable`, `web-design`
