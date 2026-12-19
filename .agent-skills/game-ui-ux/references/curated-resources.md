# Curated Game UI/UX Resources, License Gates & Offline Checklists

Curated external references paired with offline-usable taxonomies, attribution templates, and accessibility checks. Do not skip the license or originality gates before shipping assets or layouts.

## Curated Resources & License Gates

| Resource | URL | Role | License / Originality Gate |
| --- | --- | --- | --- |
| Game UI Database | <https://www.gameuidatabase.com> | Searchable reference screenshots across shipped games (HUD, menus, inventory, shop, dialog, settings). | **Study only.** Do not copy layouts, distinctive visual motifs, art, or copy verbatim. Run [audit-reference-originality](../../audit-reference-originality/SKILL.md) before release when references informed a screen. |
| Game-icons.net | <https://game-icons.net> | 4,000+ free SVG/PNG game icons for HUDs, skills, items, and status badges. | **CC BY 3.0 default — attribution in `CREDITS.md` is required.** Check each individual icon page for author credit and exceptions (a subset carries CC0 or custom notes). |
| Google Fonts | <https://fonts.google.com> | Open-licensed webfonts and UI typefaces suitable for in-game HUDs and menus. | **Verify per-font license** (typically **SIL OFL 1.1** or **Apache 2.0**). Bundle `OFL.txt` or `LICENSE.txt` with shipped builds, and verify **CJK, diacritic, and fallback glyph coverage** plus legibility at target DPI and UI scale. |
| Game Accessibility Guidelines | <https://gameaccessibilityguidelines.com> | Tiered checklist (Basic / Intermediate / Advanced) for inclusive game design and UI/UX. | Reference checklist only. Does not replace target-device testing, platform certification (e.g., Xbox Accessibility Guidelines), or legal advice. |

## Offline UI Reference Filtering Taxonomy (`gameuidatabase.com`)

Filter reference screenshots deliberately to answer one contract question at a time:

| Screen Type | Input Modes to Check | What to Extract (Structural) | What Never to Copy |
| --- | --- | --- | --- |
| HUD (combat, status, minimap) | Mouse/KB, Gamepad, Touch | Urgency grouping, safe-area anchoring, numeric/icon density, low-contrast vs active states. | Proprietary frames, color-coded brand motifs, exact widget geometry. |
| Main / Pause Menu | Mouse/KB, Gamepad, Touch | Primary-action dominance, resume/quit safety, modal dim layers, entry/exit flow. | Logo lockups, title artwork, distinctive menu framing. |
| Inventory / Equipment | Mouse/KB, Gamepad | Grid vs list density, sort/filter affordances, compare tooltip placement, slot focus rings. | Specific rarity palettes paired with unique iconography or copy. |
| Shop / Loadout | Mouse/KB, Gamepad, Touch | Currency readability, confirm/cancel friction, owned vs locked state, error/insufficient funds feedback. | Storefront branding, exact pricing/bundle structures. |
| Dialog / Subtitles | Mouse/KB, Gamepad, Touch | Speaker labeling, line length/wrapping, advance/skip prompts, subtitle background contrast. | Character portraits, script phrasing, custom dialogue UI frames. |
| Settings / Accessibility | Mouse/KB, Gamepad | Tab grouping, live preview, reset-to-default placement, reachability before gameplay starts. | Brand-specific toggle artwork. |
| Map / World Overlay | Mouse/KB, Gamepad, Touch | Legend legibility, zoom/pan hints, pin clustering, fog-of-war contrast. | World art, landmark symbols. |
| Loading / Empty / Error | Mouse/KB, Gamepad, Touch | Recovery path, offline/reconnect cues, non-blocking progress feedback, clear retry action. | Flavor text or mascot art. |

## Offline Accessibility Audit Checklist (`gameaccessibilityguidelines.com`)

Use this alongside `game-ui-contract.json` when auditing a game UI.

### Basic (Baseline Ship Gate)
- [ ] Controls are remappable (keyboard, mouse buttons, and gamepad bindings where supported).
- [ ] Default text size and UI contrast are legible at target viewing distance (desk vs couch/TV vs handheld).
- [ ] Critical states never rely on color alone (pair color with shape, icon, label, or pattern).
- [ ] Speech has readable subtitles with clear contrast backing.
- [ ] Separate volume controls exist for master, music, SFX, and voice/dialogue.
- [ ] Pause and save/checkpoint flows allow stepping away without unfair loss where genre permits.
- [ ] No unwarned rapid flashing, strobe, or high-contrast pattern triggers that risk photosensitive harm.

### Intermediate (Strong Multi-Device & Assistive Support)
- [ ] Every menu and setting screen is fully navigable with keyboard and controller (visible focus, logical order, reliable back).
- [ ] HUD scale and text scale can be adjusted independently without clipping or overlapping safe areas.
- [ ] Hold-based actions offer toggle alternatives (aim, sprint, crouch, interact, radial wheels).
- [ ] Reduced-motion toggle disables or softens camera shake, head bob, parallax, and bouncy UI animations while preserving cues.
- [ ] Important audio cues have redundant visual indicators (directional markers, icons, captions).
- [ ] Difficulty/assist toggles let players tune reaction windows, aim assist, or combat pressure where appropriate.
- [ ] Plain, unambiguous language with on-demand tutorial/control recall.

### Advanced (Inclusive Best-in-Class Targets)
- [ ] Screen-reader / UI narration hooks expose labels, roles, values, and focus changes cleanly.
- [ ] Mono audio option and full closed captions including non-speech SFX and speaker names.
- [ ] One-handed / single-stick control presets and copilot / split-input support where applicable.
- [ ] Per-axis analog sensitivity, deadzone, and inversion overrides (plus independent axis remapping).
- [ ] High-contrast outline / silhouette mode separates actors, interactables, and hazards from backgrounds.
- [ ] Complete localization layout resilience including CJK glyph coverage, fallback fonts, plural rules, and RTL mirroring where supported.

## Copy-Pasteable `CREDITS.md` Attribution Snippet

Record real icon filenames, authors, font families, and exact license files before release. Replace bracketed placeholders:

```markdown
## Icons
Icons from [Game-icons.net](https://game-icons.net), licensed under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/):
- `[icon-name]` by [Author Name] — `https://game-icons.net/1x1/[author]/[icon-name].html` (modified: [none / recolored / cropped / outlined])
- `[icon-name]` by [Author Name] — `https://game-icons.net/1x1/[author]/[icon-name].html` (modified: [none / recolored / cropped / outlined])

## Fonts
- **[Font Family Name]** — licensed under [SIL Open Font License 1.1 / Apache License 2.0]. License text bundled at `licenses/[FontName]-OFL.txt` (or `LICENSE.txt`). Source: `https://fonts.google.com/specimen/[Font-Slug]`.
  - Verified glyph coverage: [Latin / Extended Latin / Korean Hangul / Japanese / Chinese / symbols / fallback chain].
```

## Notes
- For originality audits comparing your shipped screens against `gameuidatabase.com` or other captures, invoke [audit-reference-originality](../../audit-reference-originality/SKILL.md).
- For font fallback and CJK expansion verification, record actual localized strings in your UI contract rather than relying on English length or pseudo-localization alone.
