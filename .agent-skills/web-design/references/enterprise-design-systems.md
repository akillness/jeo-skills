# Enterprise Design Systems Reference

A clean-room engineering synthesis of four public design systems — **Apple Human Interface Guidelines (HIG)**, **Google Material Design 3 (M3)**, **Microsoft Fluent 2**, and **IBM Carbon Design System**. All documentation copyrights and trademarks belong to their respective owners; zero proprietary assets, icons, fonts, or verbatim prose are bundled.

Official links were verified returning HTTP 200 on `2026-12-27`. Upstream URL reorganizations recorded during verification are noted inline below.

## Side-by-Side Comparison Matrix

| Dimension | Apple HIG | Google Material Design 3 | Microsoft Fluent 2 | IBM Carbon Design System |
| --- | --- | --- | --- | --- |
| **Base spacing unit** | Points (`pt`), 4pt / 8pt spatial rhythm | `dp` (layout) / `sp` (type), 4dp micro / 8dp structural | 4px base unit (`px` web, `dp` Android, `pt` iOS) | **8px** mini-unit (2x Grid; scale uses 2, 4, and 8px multiples) |
| **Spacing ramp** | Safe-area-aware 4/8/12/16/20/24/32pt rhythm | 4dp increments; 8/16/24/32dp layout gaps | `0, 2, 4, 6, 8, 10, 12, 16, 20, 24, 28, 32, 36, 40, 48, 52, 56` | 13 tokens: `$spacing-01` (`2px`) to `$spacing-13` (`160px`) |
| **Grid & columns** | Adaptive stacks, safe-area guides, split views | Canonical 1–3 pane layouts (`24dp` pane spacer) | 12-column grid (fixed, stretch, or hybrid) | 2x Grid: 4 / 8 / 16 columns; `32px` standard gutter |
| **Breakpoints / size classes** | Compact vs Regular horizontal/vertical traits | Compact `<600`, Medium `600–839`, Expanded `840–1199`, Large `1200–1599`, Extra-large `>=1600` (`dp`) | 6 size classes: small `320`, medium `480`, large `640`, x-large `1024`, xx-large `1366`, xxx-large `1920` (`px`) | `sm` `320`, `md` `672`, `lg` `1056`, `xlg` `1312`, `max` `1584` (`px`) |
| **Minimum touch / pointer targets** | `44 × 44 pt` (iOS/iPadOS); `60 × 60 pt` (spatial) | `48 × 48 dp` minimum interactive hit region | `44 × 44` (iOS / web); `48 × 48` (Android) | Comfortable click/touch bounds scaled to container size |
| **Typography model** | Dynamic Type; `17pt` body baseline; dynamic optical sizes (looser tracking at small sizes) | 5 roles × 3 sizes (`Display`, `Headline`, `Title`, `Body`, `Label`); `16sp`/`14sp` anchors | System-native ramp; `Body 1` `14px/20px`, `Caption 1` `12px/16px` | Dual sets: Productive (`-01`, `14px` fixed) vs Expressive (`-02`, `16px` fluid) |
| **Color / surface / elevation** | Semantic adaptive colors + translucent materials/vibrancy | Algorithmic color roles + 5 tonal surface containers + subtle Z-elevation | Paired key + ambient shadow ramp (`shadow2`–`shadow64`) + subtle strokes | 4 themes (White, Gray 10, Gray 90, Gray 100) + `layer-01/02/03` |
| **Interactive states** | Subtle tint, highlight, press feedback, keyboard focus | State layers (hover, focus, pressed, dragged) | Progressive `Rest → Hover → Pressed → Selected`; focus stroke | Crisp border/background shifts + high-contrast 2px focus ring |
| **Best-fit product & stack** | Consumer apps, editorial tools, calm productivity, macOS/iOS-aligned web | Cross-platform consumer/SaaS web, mobile-first apps, Android/Flutter/adaptive React | Enterprise productivity, workspace suites, M365/Azure/Windows-adjacent React apps | Complex B2B consoles, observability/analytics dashboards, high-density tables |

---

## 1. Apple Human Interface Guidelines (HIG)

### Key Quantified Rules
- **Spatial layout & safe areas**: Express layout dimensions in logical points (`pt`) so spacing stays consistent across display densities. Keep primary content inside safe areas (`safeAreaLayoutGuide` natively; CSS `env(safe-area-inset-*)` on notched/mobile web viewports) clear of camera housings, rounded corners, home indicators, and system bars.
- **Margins & whitespace rhythm**: Use predictable 4pt/8pt multiples with generous breathing room (`16pt` compact edge margins, `20pt+` regular margins). Rely on whitespace, alignment, and progressive disclosure (menus, disclosure groups, nested panes) instead of nested borders to communicate structure.
- **Visual hierarchy**: Place primary titles and actions at top/leading edges following reading order. Use alignment to signal peers and indentation to signal subordination.
- **Minimum touch targets**: Keep interactive hit regions at least **`44 × 44 pt`** on iOS/iPadOS touch surfaces (expand invisible padding around smaller icons such as `24pt` glyphs). Spatial interfaces scale up to **`60 × 60 pt`**.
- **Typography (Dynamic Type)**: Center iOS/iPadOS body text around **`17 pt`** with ~`22 pt` leading (`16 pt` on watchOS, `13 pt` on macOS). Current Apple system fonts (SF Pro) use **dynamic optical sizes** that automatically merge Text and Display across point sizes, so a fixed `20 pt` Text/Display split is no longer required; smaller text sizes use **looser tracking** to preserve legibility. Containers must wrap and grow vertically so scaled text never clips.
- **Color, materials & elevation**: Use semantic adaptive color roles (primary/secondary/tertiary label, background, grouped background, separator) that switch cleanly between light and dark appearance. Separate floating bars and panels using subtle translucent materials and vibrancy instead of heavy drop shadows.

### Verified Official Links
- Layout: https://developer.apple.com/design/human-interface-guidelines/layout
- Typography: https://developer.apple.com/design/human-interface-guidelines/typography
- Color: https://developer.apple.com/design/human-interface-guidelines/color
- Materials: https://developer.apple.com/design/human-interface-guidelines/materials
- Designing for iOS: https://developer.apple.com/design/human-interface-guidelines/designing-for-ios

---

## 2. Google Material Design 3 (M3)

> **Verified URL note**: M3 rebranded "Window Size Classes" to **Breakpoints**. The legacy `/foundations/layout/applying-layout/window-size-classes` path returns `404`. Use the live URLs listed below for Breakpoints, Grids & Spacing, and Panes.

### Key Quantified Rules
- **Spacing grid**: Measure layout geometry in `dp` and type in `sp`. Use **`4 dp`** increments for tight micro-spacing (icon-to-label gaps, chip internals) and **`8 dp`** multiples (`8 / 16 / 24 / 32 dp`) for margins, card padding, and structural gaps.
- **Breakpoints (formerly Window Size Classes)**:

| Breakpoint | Width Range (`dp`) | Outer Margin | Panes & Navigation Pattern |
| --- | --- | --- | --- |
| **Compact** | `< 600` | `16 dp` | 1 pane; bottom navigation bar |
| **Medium** | `600–839` | `24 dp` | 1–2 panes; navigation rail |
| **Expanded** | `840–1199` | `24 dp` | 2 panes (`24 dp` spacer); rail or **expanded navigation rail** |
| **Large** | `1200–1599` | `24 dp` | 2 panes; **expanded navigation rail** (drawer only if legacy pattern requires it) |
| **Extra-large** | `>= 1600` | `24 dp` | 2–3 panes; wide desktop workspace with **expanded navigation rail** |

- **Canonical layouts**:
  - **List-Detail**: Master collection paired with item detail view (stacks on Compact; split side-by-side at Medium/Expanded+).
  - **Supporting Pane**: Primary work canvas plus contextual metadata/comments pane (bottom sheet on Compact/Medium; side pane at Expanded+).
  - **Feed**: Configurable multi-column card grid for high-volume scanning.
- **Minimum touch targets**: Enforce **`48 × 48 dp`** hit targets for every interactive control (buttons, checkboxes, icon buttons, list rows), expanding tap bounds beyond smaller visual icons (e.g., `24 dp`).
- **Typography scale**: 5 semantic roles × 3 sizes (`Display`, `Headline`, `Title`, `Body`, `Label` × `Large` / `Medium` / `Small`). Core reading/UI anchors: `Body Large` **`16 sp`**, `Body Medium` **`14 sp`**, `Title Medium` **`16 sp`**, `Label Large` **`14 sp`** (buttons and labels).
- **Color roles & tonal elevation**: Bind UI surfaces to semantic roles (`primary` / `on-primary` / `primary-container`, `secondary`, `tertiary`, `error`) and five neutral tonal surface containers (`surface-container-lowest`, `low`, `default`, `high`, `highest`). Prefer tonal surface stepping plus restrained Z-axis elevation levels (`0 / 1 / 3 / 6 / 8 / 12 dp`) over heavy shadows.

### Verified Official Links
- Canonical Layouts: https://m3.material.io/foundations/layout/canonical-layouts
- Breakpoints (replaces Window Size Classes): https://m3.material.io/foundations/layout/breakpoints
- Spacing: https://m3.material.io/foundations/layout/grids-spacing/spacing
- Scaffold Panes: https://m3.material.io/foundations/layout/scaffold/panes
- Color Roles: https://m3.material.io/styles/color/roles
- Elevation Overview: https://m3.material.io/styles/elevation/overview
- Type Scale Tokens: https://m3.material.io/styles/typography/type-scale-tokens

---

## 3. Microsoft Fluent 2

### Key Quantified Rules
- **Spacing ramp (`4px` base unit)**: Anchor padding and margins to a **`4px`** global unit (`px` web / `dp` Android / `pt` iOS). The full official Fluent 2 spacing ramp is **`0, 2, 4, 6, 8, 10, 12, 16, 20, 24, 28, 32, 36, 40, 48, 52, 56`** (`px` / `dp` / `pt`). Keep component-internal spacers distinct from page-level layout gutters.
- **12-column grid & 6 size classes**: Organize page layouts with a **12-column** grid defining columns, base-unit gutters, and fixed or percentage outer margins across fixed, stretch, or hybrid behaviors. Fluent 2 defines six responsive size classes: **small** (`320px`), **medium** (`480px`), **large** (`640px`), **x-large** (`1024px`), **xx-large** (`1366px`), and **xxx-large** (`1920px`). Preserve readable layout reflow down to **`320px`** (equivalent to 400% zoom) without horizontal overflow.
- **Minimum touch / pointer targets**: Keep interactive hit targets at least **`44 × 44`** on **iOS and web**, and **`48 × 48`** on **Android**.
- **Corner radius ramp**:
  - `None` (`0px`): top/nav bars, tab bars
  - `Small` (`2px`): compact badges and elements `< 32px`
  - `Medium` (`4px`): standard buttons, inputs, dropdowns
  - `Large` (`8px`): cards and large buttons
  - `X-Large` (`12px`): sheets, popovers, large containers
  - `Circular` (`50%`): avatars and presence badges
- **Elevation & shadows**: Pair a crisp directional key shadow (edge definition) with a soft ambient shadow (depth separation) along blur-named steps (`shadow2` = `2px` blur through `shadow4`, `shadow8`, `shadow16`, `shadow28`, `shadow64` = `64px` blur). Flat/desktop-native surfaces may substitute a subtle `1px` neutral stroke for the key shadow.
- **Typography ramp**: Favor system-native legibility (`Segoe UI Variable` / platform equivalents). Key anchors: `Caption 1` **`12px / 16px`**, `Body 1` **`14px / 20px`**, `Body 2` / `Subtitle 2` **`16px / 22px`**, `Subtitle 1` **`20px / 26px`** per the Fluent 2 web typography documentation (note: the published `@fluentui/tokens` package sets `lineHeightBase500` to `28px` — record which source your project follows in `DESIGN.md`), `Title 3` **`24px / 32px`**, `Title 1` **`32px / 40px`**.
- **Interactive states & contrast**: Progress controls visibly through `Rest → Hover → Pressed → Selected` (typically darkening subtly across active steps). Express keyboard focus with a dedicated thick outline stroke rather than a fill-only change. Maintain WCAG AA contrast (**`>= 4.5:1`** text, **`>= 3:1`** icons/UI boundaries) in every state.

### Verified Official Links
- Layout: https://fluent2.microsoft.design/layout
- Typography: https://fluent2.microsoft.design/typography
- Elevation: https://fluent2.microsoft.design/elevation
- Color: https://fluent2.microsoft.design/color
- Shapes: https://fluent2.microsoft.design/shapes

---

## 4. IBM Carbon Design System

> **Verified URL note**: Legacy `/elements/...` paths 301-redirect to `https://www.carbondesignsystem.com/building-blocks/foundations/...`. Both the requested `/building-blocks/...` overview URL and its canonical `www.` destination return HTTP 200.

### Key Quantified Rules
- **Spacing scale (`$spacing-01` to `$spacing-13`)**: Anchored to the **`8px` mini-unit** of the 2x Grid; the spacing scale uses multiples of **`2`, `4`, and `8` px**:
  - `$spacing-01`: `2px` (`0.125rem`)
  - `$spacing-02`: `4px` (`0.25rem`)
  - `$spacing-03`: `8px` (`0.5rem`)
  - `$spacing-04`: `12px` (`0.75rem`)
  - `$spacing-05`: `16px` (`1rem`)
  - `$spacing-06`: `24px` (`1.5rem`)
  - `$spacing-07`: `32px` (`2rem`)
  - `$spacing-08`: `40px` (`2.5rem`)
  - `$spacing-09`: `48px` (`3rem`)
  - `$spacing-10`: `64px` (`4rem`)
  - `$spacing-11`: `80px` (`5rem`)
  - `$spacing-12`: `96px` (`6rem`)
  - `$spacing-13`: `160px` (`10rem`)
- **2x Grid & 5 breakpoints**:

| Breakpoint | Width Threshold (`px`) | Columns | Outer Margin | Standard Gutter |
| --- | --- | --- | --- | --- |
| **`sm`** | `320` (`< 672`) | 4 | `0px` | `32px` (`16px` per side) |
| **`md`** | `672` (`672–1055`) | 8 | `16px` | `32px` (`16px` per side) |
| **`lg`** | `1056` (`1056–1311`) | 16 | `16px` | `32px` (`16px` per side) |
| **`xlg`** | `1312` (`1312–1583`) | 16 | `16px` | `32px` (`16px` per side) |
| **`max`** | `1584` (`>= 1584`) | 16 | `24px` | `32px` (`16px` per side) |

  Use **narrow (`16px`)** or **condensed (`1px`)** grid modes when presenting high-density enterprise data tables or tiled metrics.
- **Productive vs. Expressive typography**:
  - **Productive (`-01`)**: **`14px`** base body with **fixed** heading sizes for dashboards, admin consoles, billing views, and multi-column forms where scan efficiency and vertical density matter.
  - **Expressive (`-02`)**: **`16px`** base body with **fluid** breakpoint-scaled headings for marketing, documentation, and narrative editorial pages.
  - Pair one neutral geometric sans with a crisp monospace family for tabular numbers, logs, IDs, and code (Carbon uses IBM Plex Sans/Mono; substitute open-license equivalents freely).
- **Themes & layer tokens**: Two light themes (**White**, **Gray 10**) and two dark themes (**Gray 90**, **Gray 100**). Separate nested containers using semantic surface layers (`layer-01`, `layer-02`, `layer-03`) and subtle borders instead of drop shadows.

### Verified Official Links
- Spacing Overview: https://carbondesignsystem.com/building-blocks/foundations/spacing/overview (canonical: https://www.carbondesignsystem.com/building-blocks/foundations/spacing/overview)
- 2x Grid Overview: https://www.carbondesignsystem.com/building-blocks/foundations/2x-grid/overview
- Typography Overview: https://www.carbondesignsystem.com/building-blocks/foundations/typography/overview
- Color Overview: https://www.carbondesignsystem.com/building-blocks/foundations/color/overview

---

## Selection & Blending Rules

1. **Choose ONE primary foundation** for grid structure, spacing scale, density, and breakpoint rules so alignment stays mathematically coherent across every page.
2. **Customize surface personality deliberately**: you may adjust brand accent hues, typeface voice, and corner softness inside `DESIGN.md` tokens, as long as contrast ratios, spacing multiples, and target sizes remain intact.
3. **Never mix incompatible grids** on the same shell (for example, do not combine Fluent 2's 12-column grid with Carbon's 16-column grid in adjacent dashboard panels).
4. **Match density to task**: use Carbon Productive (`14px`) or Fluent 2 (`Body 1 14px`) for dense workspaces and tables; use Apple HIG (`17pt`) or M3 (`Body Large 16sp`) / Carbon Expressive (`16px`) for reading-heavy, consumer, or editorial surfaces.
