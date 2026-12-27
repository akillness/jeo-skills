# Design Tokens & `DESIGN.md` Blueprint

Before creating or editing any page, layout, or UI component, complete the **spec-first pre-edit gate**. Designing "by feel" causes inconsistent spacing, broken alignment, cramped controls, and weak visual hierarchy across desktop, tablet, and mobile viewports.

## 1. Mandatory Spec-First Pre-Edit Gate

Run the offline read-only preflight against the target project directory:

```bash
python3 scripts/preflight.py --json --project /abs/path/to/project
```

- If `DESIGN.md` and token files **already exist**: read them completely before editing UI code, and use only defined tokens rather than hard-coded hex values or arbitrary pixel offsets.
- If `project_ready` is `false`: author `DESIGN.md`, `tokens.css`, and (when the project consumes structured tokens) `tokens.json` **first**, then build or refactor components against those tokens.
- For multi-product token governance or shared primitive API contracts across several apps, route ownership to `design-system`. For Stitch MCP `.stitch/DESIGN.md` generation, route to `stitch-skills` (`design-md`). For Impeccable's `PRODUCT.md`/`DESIGN.md` commands, route to `impeccable`.

---

## 2. Reusable `DESIGN.md` Contract Template

Save as `DESIGN.md` at the project root (or `docs/DESIGN.md` if repository conventions keep specs under `docs/`):

```markdown
# DESIGN.md — <Product Name>

## 1. Product Positioning & Target Users
- **Product type**: (marketing site | consumer app | productivity workspace | enterprise data console)
- **Primary users & tasks**:
- **Tech stack**: (HTML/CSS | Tailwind v4 | React/Next.js | other)
- **Density target**: (spacious | balanced | productive/dense)

## 2. Primary Design System Foundation
- **Chosen primary system**: (Apple HIG | Material Design 3 | Microsoft Fluent 2 | IBM Carbon)
- **Why this system fits**:
- **Intentional overrides / blending rules**: (e.g., brand accent palette, custom font pairing, corner radius adjustments — never mix incompatible grids)

## 3. Typography & Measure
- **Sans / Display family**: (fallback stack included)
- **Mono family** (data, IDs, code):
- **Type mode**: (Dynamic / Fluid Expressive | Fixed Productive)
- **Body size & line-height**: (e.g., `16px / 1.5` or `14px / 20px`)
- **Reading measure**: `45ch`–`75ch` max width for prose blocks
- **Scale anchors**: Display / H1 / H2 / H3 / Body / Small / Caption

## 4. Semantic Color Roles (Light & Dark)
- **Light surface roles**: `bg`, `surface-1`, `surface-2`, `border`, `text`, `text-muted`
- **Dark surface roles**: `bg`, `surface-1`, `surface-2`, `border`, `text`, `text-muted`
- **Accent & semantic feedback**: `accent`, `on-accent`, `danger`, `warning`, `success`, `focus`
- **Contrast contract**: normal text `>= 4.5:1`; large text (`>= 24px` or `18.66px` bold) and UI boundaries/icons `>= 3.0:1`

## 5. Spacing Scale (4px / 8px Base Rhythm)
- **Base unit**: `4px` (with optional `2px` micro-step for Carbon/Fluent)
- **Tokens**: `space-0-5` (`2px`), `space-1` (`4px`), `space-2` (`8px`), `space-3` (`12px`), `space-4` (`16px`), `space-6` (`24px`), `space-8` (`32px`), `space-10` (`40px`), `space-12` (`48px`), `space-16` (`64px`)

## 6. Grid & Responsive Breakpoints
- **Grid columns**: (e.g., `4` mobile / `8` tablet / `12` or `16` desktop)
- **Outer margins & gutters**:
- **Max content width**:
- **Breakpoints**: Mobile `390px` (floor `320px`), Tablet `768px`, Desktop `1056px`/`1200px`/`1440px`

## 7. Radii, Elevation & Surface Layering
- **Corner radii**: `none` (`0px`), `sm`, `md`, `lg`, `xl`, `full` (`9999px`)
- **Elevation strategy**: (tonal layers / hairline borders / key+ambient shadow ramp)

## 8. Component Sizing & Touch Targets
- **Minimum touch target**: `44 × 44px` (HIG) or `48 × 48px` (M3); never below `24 × 24px` (WCAG 2.2 AA floor)
- **Control heights**: `sm` (`32px`), `md` (`40px`/`44px`), `lg` (`48px`)
- **Icon sizes**: `16px`, `20px`, `24px` (expand interactive hit area via padding)

## 9. Interactive States & Accessibility
- **States required**: `rest`, `hover`, `active/pressed`, `selected`, `disabled`, `focus-visible`
- **Focus ring**: visible `2px` solid ring with `2px` offset (`--color-focus`); never remove outline without replacement
- **Motion preference**: honor `prefers-reduced-motion: reduce`

## 10. Multi-Viewport Verification Targets
- **Desktop**: `1440 × 900`
- **Tablet**: `768 × 1024`
- **Mobile**: `390 × 844` (optional reflow floor: `320 × 568`)
- **Pass criteria**: zero horizontal overflow, zero clipping, verified contrast and touch targets in light and dark themes
```

---

## 3. CSS Custom Properties Starter (`tokens.css`)

Adapt the values to your chosen primary system while preserving the 8 token namespaces (`--font-*`, `--color-*`, `--space-*`, `--grid-*`, `--radius-*`, `--shadow-*`, `--size-*`, plus responsive breakpoint media rules):

```css
:root {
  /* --font-* */
  --font-sans: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  --font-size-xs: 0.75rem;    /* 12px */
  --font-size-sm: 0.875rem;   /* 14px — Fluent Body 1 / Carbon Productive */
  --font-size-base: 1rem;     /* 16px — M3 Body Large / Carbon Expressive */
  --font-size-lg: 1.0625rem;  /* 17px — Apple HIG iOS Body baseline */
  --font-size-xl: 1.25rem;    /* 20px */
  --font-size-2xl: 1.5rem;    /* 24px */
  --font-size-3xl: 2rem;      /* 32px */
  --font-line-tight: 1.25;
  --font-line-normal: 1.5;
  --font-weight-regular: 400;
  --font-weight-medium: 500;
  --font-weight-semibold: 600;
  --font-weight-bold: 700;

  /* --color-* (light theme; verify >= 4.5:1 text contrast, >= 3:1 UI/focus) */
  --color-bg: #ffffff;
  --color-surface-1: #f4f4f6;
  --color-surface-2: #e9eaee;
  --color-text: #16161a;
  --color-text-muted: #52525b;
  --color-border: #c8cbd2;
  --color-accent: #0f62fe;
  --color-accent-hover: #0043ce;
  --color-on-accent: #ffffff;
  --color-danger: #c62828;
  --color-focus: #0f62fe;

  /* --space-* (strict 4px / 8px base rhythm; 2px micro-step optional) */
  --space-0-5: 0.125rem;  /* 2px */
  --space-1: 0.25rem;     /* 4px */
  --space-2: 0.5rem;      /* 8px */
  --space-3: 0.75rem;     /* 12px */
  --space-4: 1rem;        /* 16px */
  --space-6: 1.5rem;      /* 24px */
  --space-8: 2rem;        /* 32px */
  --space-10: 2.5rem;     /* 40px */
  --space-12: 3rem;       /* 48px */
  --space-16: 4rem;       /* 64px */

  /* --grid-* (mobile-first defaults; override at breakpoints below) */
  --grid-columns: 4;
  --grid-gutter: 1rem;      /* 16px mobile; widen to 24px/32px on desktop */
  --grid-margin: 1rem;      /* 16px mobile */
  --grid-max-width: 90rem;  /* 1440px */

  /* --radius-* */
  --radius-none: 0px;
  --radius-sm: 2px;
  --radius-md: 4px;
  --radius-lg: 8px;
  --radius-xl: 12px;
  --radius-full: 9999px;

  /* --shadow-* (restrained key + ambient pairs; swap to borders for flat Carbon) */
  --shadow-none: none;
  --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.08), 0 0 1px rgba(0, 0, 0, 0.06);
  --shadow-md: 0 4px 8px rgba(0, 0, 0, 0.10), 0 0 2px rgba(0, 0, 0, 0.06);
  --shadow-lg: 0 12px 28px rgba(0, 0, 0, 0.14), 0 0 2px rgba(0, 0, 0, 0.08);

  /* --size-* */
  --size-touch-min: 44px;   /* use 48px when targeting Material Design 3 */
  --size-control-sm: 32px;
  --size-control-md: 40px;
  --size-control-lg: 48px;
  --size-icon-sm: 16px;
  --size-icon-md: 20px;
  --size-icon-lg: 24px;
}

/* Dark theme via attribute or OS preference */
[data-theme="dark"] {
  --color-bg: #111318;
  --color-surface-1: #1a1d24;
  --color-surface-2: #242833;
  --color-text: #f4f4f6;
  --color-text-muted: #b0b5c0;
  --color-border: #3d4352;
  --color-accent: #5291ff;
  --color-accent-hover: #78a9ff;
  --color-on-accent: #0b101b;
  --color-danger: #ff6b6b;
  --color-focus: #78a9ff;
}

@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --color-bg: #111318;
    --color-surface-1: #1a1d24;
    --color-surface-2: #242833;
    --color-text: #f4f4f6;
    --color-text-muted: #b0b5c0;
    --color-border: #3d4352;
    --color-accent: #5291ff;
    --color-accent-hover: #78a9ff;
    --color-on-accent: #0b101b;
    --color-danger: #ff6b6b;
    --color-focus: #78a9ff;
  }
}

/* Responsive grid breakpoints (align with chosen primary system) */
@media (min-width: 600px) {
  :root {
    --grid-columns: 8;
    --grid-gutter: 1.5rem;
    --grid-margin: 1.5rem;
  }
}

@media (min-width: 1056px) {
  :root {
    --grid-columns: 12; /* set to 16 for IBM Carbon 2x Grid */
    --grid-gutter: 1.5rem; /* set to 2rem (32px) for standard Carbon */
    --grid-margin: 2rem;
  }
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

---

## 4. JSON Design Tokens Blueprint (`tokens.json`)

Use a DTCG-friendly structure mirroring all eight groups (`font`, `color`, `space`, `grid`, `radius`, `shadow`, `size`, `breakpoint`):

```json
{
  "font": {
    "sans": { "$value": "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif", "$type": "fontFamily" },
    "mono": { "$value": "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace", "$type": "fontFamily" },
    "size": {
      "xs": { "$value": "0.75rem", "$type": "dimension" },
      "sm": { "$value": "0.875rem", "$type": "dimension" },
      "base": { "$value": "1rem", "$type": "dimension" },
      "lg": { "$value": "1.0625rem", "$type": "dimension" },
      "xl": { "$value": "1.25rem", "$type": "dimension" }
    }
  },
  "color": {
    "light": {
      "bg": { "$value": "#ffffff", "$type": "color" },
      "surface1": { "$value": "#f4f4f6", "$type": "color" },
      "surface2": { "$value": "#e9eaee", "$type": "color" },
      "text": { "$value": "#16161a", "$type": "color" },
      "textMuted": { "$value": "#52525b", "$type": "color" },
      "border": { "$value": "#c8cbd2", "$type": "color" },
      "accent": { "$value": "#0f62fe", "$type": "color" },
      "onAccent": { "$value": "#ffffff", "$type": "color" },
      "focus": { "$value": "#0f62fe", "$type": "color" }
    },
    "dark": {
      "bg": { "$value": "#111318", "$type": "color" },
      "surface1": { "$value": "#1a1d24", "$type": "color" },
      "surface2": { "$value": "#242833", "$type": "color" },
      "text": { "$value": "#f4f4f6", "$type": "color" },
      "textMuted": { "$value": "#b0b5c0", "$type": "color" },
      "border": { "$value": "#3d4352", "$type": "color" },
      "accent": { "$value": "#5291ff", "$type": "color" },
      "onAccent": { "$value": "#0b101b", "$type": "color" },
      "focus": { "$value": "#78a9ff", "$type": "color" }
    }
  },
  "space": {
    "0_5": { "$value": "2px", "$type": "dimension" },
    "1": { "$value": "4px", "$type": "dimension" },
    "2": { "$value": "8px", "$type": "dimension" },
    "3": { "$value": "12px", "$type": "dimension" },
    "4": { "$value": "16px", "$type": "dimension" },
    "6": { "$value": "24px", "$type": "dimension" },
    "8": { "$value": "32px", "$type": "dimension" },
    "12": { "$value": "48px", "$type": "dimension" },
    "16": { "$value": "64px", "$type": "dimension" }
  },
  "grid": {
    "columnsMobile": { "$value": 4, "$type": "number" },
    "columnsTablet": { "$value": 8, "$type": "number" },
    "columnsDesktop": { "$value": 12, "$type": "number" },
    "gutterDesktop": { "$value": "24px", "$type": "dimension" },
    "maxWidth": { "$value": "1440px", "$type": "dimension" }
  },
  "radius": {
    "none": { "$value": "0px", "$type": "dimension" },
    "sm": { "$value": "2px", "$type": "dimension" },
    "md": { "$value": "4px", "$type": "dimension" },
    "lg": { "$value": "8px", "$type": "dimension" },
    "xl": { "$value": "12px", "$type": "dimension" },
    "full": { "$value": "9999px", "$type": "dimension" }
  },
  "shadow": {
    "none": { "$value": "none", "$type": "shadow" },
    "sm": { "$value": "0 1px 2px rgba(0,0,0,0.08), 0 0 1px rgba(0,0,0,0.06)", "$type": "shadow" },
    "md": { "$value": "0 4px 8px rgba(0,0,0,0.10), 0 0 2px rgba(0,0,0,0.06)", "$type": "shadow" },
    "lg": { "$value": "0 12px 28px rgba(0,0,0,0.14), 0 0 2px rgba(0,0,0,0.08)", "$type": "shadow" }
  },
  "size": {
    "touchMin": { "$value": "44px", "$type": "dimension" },
    "controlSm": { "$value": "32px", "$type": "dimension" },
    "controlMd": { "$value": "40px", "$type": "dimension" },
    "controlLg": { "$value": "48px", "$type": "dimension" }
  },
  "breakpoint": {
    "mobileReflow": { "$value": "320px", "$type": "dimension" },
    "mobile": { "$value": "390px", "$type": "dimension" },
    "m3Medium": { "$value": "600px", "$type": "dimension" },
    "tablet": { "$value": "768px", "$type": "dimension" },
    "carbonLg": { "$value": "1056px", "$type": "dimension" },
    "desktop": { "$value": "1440px", "$type": "dimension" }
  }
}
```

---

## 5. Tailwind v4 `@theme` & Component Binding Rules

- In Tailwind v4 projects, map the CSS custom properties inside `@theme` (e.g., `--color-accent: var(--color-accent); --spacing-4: var(--space-4); --radius-md: var(--radius-md);`) so utility classes resolve directly to your single token source.
- **No magic values in components**: avoid raw hex codes (`#3b82f6`), off-scale gaps (`13px`, `19px`), or ad-hoc border radii (`7px`). If a legitimate new value is needed, add it to `DESIGN.md` and `tokens.css`/`tokens.json` first.
- Keep component-level fluid adaptations using CSS `@container` queries when a component appears in multiple slot widths (for example, a card inside a sidebar vs main grid), and page-shell layout shifts using `@media` breakpoints.
