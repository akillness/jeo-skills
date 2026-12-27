# Closed-Loop Visual Verification Workflow

Never stop at writing CSS or giving theoretical design advice. Every UI build or visual edit must pass a **localhost live render → multi-viewport capture → structured DOM & visual audit → proactive auto-fix → re-verify** loop until zero layout or visual defects remain.

## 1. Seven-Stage Verification Pipeline

```text
1. Read DESIGN.md & tokens (run scripts/preflight.py --json --project <dir>)
        ↓
2. Implement or modify UI using only defined tokens
        ↓
3. Start localhost dev/preview server (127.0.0.1 / localhost only)
        ↓
4. Capture 3 mandatory viewports:
   Desktop 1440×900  |  Tablet 768×1024  |  Mobile 390×844
        ↓
5. Run structured DOM + visual defect audit on every screenshot
        ↓
6. Proactively auto-fix every detected defect in source/tokens
        ↓
7. Re-capture all affected viewports & re-verify (repeat until 0 defects)
```

---

## 2. Mandatory Viewport Matrix

| Viewport | Dimensions (`W × H`) | Primary Defect Classes Caught |
| --- | --- | --- |
| **Desktop** | `1440×900` | Excessive line length (`> 75ch`), stretched cards, unbalanced columns, weak hero framing, missing above-the-fold CTA |
| **Tablet** | `768×1024` | Broken nav collapse, cramped 2-column wrapping, sidebar/content collisions, awkward medium-width grids |
| **Mobile** | `390×844` | Horizontal overflow, undersized touch targets, stacked padding collisions, clipped buttons/badges, unreadable labels |
| *Optional reflow floor* | `320×568` | WCAG 1.4.10 Reflow / 400% zoom failure check |
| *Optional dark pass* | `1440×900` + `390×844` | `prefers-color-scheme: dark` contrast and invisible borders/focus rings |

Capture both the **above-the-fold viewport** and a **full-page screenshot** at each mandatory size when pages scroll vertically.

---

## 3. Structured DOM + Visual Audit Checklist

Evaluate both **quantitative DOM checks** and **visual screenshot inspection** at every viewport:

### Quantitative DOM Checks
- **Zero horizontal overflow**: compare `document.documentElement.scrollWidth` against **`document.documentElement.clientWidth`** (and the requested viewport width, e.g., `390` on mobile) across `1440×900`, `768×1024`, and `390×844` (`0px` tolerance for unintended scrollbars). Do **not** compare against `window.innerWidth`: under Playwright mobile emulation (`is_mobile: true` / device presets), Chromium expands `window.innerWidth` to fit overflowing content, producing a false `0` overflow reading while the page actually overflows horizontally.
- **No clipped text/cards**: inspect boxes with `overflow: hidden` / `overflow-x: clip` and verify key copy, badges, and buttons do not truncate (`scrollHeight <= clientHeight` and `scrollWidth <= clientWidth` where truncation is unintended).
- **Loaded media**: every visible `<img>` reports `complete && naturalWidth > 0`; reserve aspect ratios to prevent layout shift.
- **Minimum touch targets**: on touch/mobile viewports, interactive controls meet the chosen system floor (`>= 44×44px` HIG or `>= 48×48px` M3; never under `24×24px` WCAG 2.2 AA floor).
- **Clean runtime**: zero `console.error` messages and zero uncaught `pageerror` exceptions.
- **Sticky/fixed clearance**: sticky headers or bottom bars never overlap headings, CTA buttons, or focused inputs (`scroll-padding-top` set when anchored).

### Visual Screenshot Inspection
- **Alignment & grid fidelity**: shared left/right edges, aligned baselines across sibling cards/KPIs, consistent form label-to-input alignment.
- **Whitespace rhythm**: padding, gaps, and section cadence follow `DESIGN.md` 4px/8px tokens; no cramped buttons/rows or accidental blank voids.
- **Visual hierarchy & typography**: distinct heading-to-body jump, readable line measure (`45–75ch`), consistent numeric tabular alignment in tables/KPIs, no awkward single-word orphans where fixable.
- **Contrast & interactive states**: text reads clearly (`>= 4.5:1` normal text, `>= 3:1` large text and control borders) in light and dark themes; `:focus-visible` ring is crisp and unclipped when tabbing.
- **Empty/error/loading states**: cards and tables remain aligned when populated with long strings, short strings, or zero rows.

### Minimal DOM Probe Snippet (run via browser automation tool)
Run with no argument by default so the `document.documentElement.clientWidth` check works unchanged at `1440`, `768`, and `390` (even under Playwright `is_mobile: true` emulation, which inflates `window.innerWidth`), or optionally pass the requested viewport width explicitly as `expectedWidth` (e.g., `1440`, `768`, or `390`):

```js
((expectedWidth) => {
  const clientWidth = document.documentElement.clientWidth;
  const scrollWidth = document.documentElement.scrollWidth;
  const targetWidth = expectedWidth || clientWidth;
  const overflowX = Math.max(scrollWidth - clientWidth, scrollWidth - targetWidth, 0);
  const brokenImages = [...document.querySelectorAll("img")]
    .filter((img) => !img.complete || img.naturalWidth === 0)
    .map((img) => img.getAttribute("src") || "<no-src>");
  const smallTargets = [...document.querySelectorAll("a, button, input, select, textarea, [role='button']")]
    .filter((el) => {
      const r = el.getBoundingClientRect();
      return r.width > 0 && r.height > 0 && (r.width < 44 || r.height < 44);
    })
    .map((el) => ({ tag: el.tagName, text: (el.innerText || "").trim().slice(0, 24), w: Math.round(el.getBoundingClientRect().width), h: Math.round(el.getBoundingClientRect().height) }));
  return { clientWidth, expectedWidth: targetWidth, scrollWidth, overflowX, brokenImages, smallTargetCount: smallTargets.length, sampleSmallTargets: smallTargets.slice(0, 8) };
})();
```

---

## 4. Browser Capture Tool Delegation

Do not hand-roll fragile browser drivers inside `web-design`. Delegate screenshot capture and DOM evaluation to the repo's dedicated browser automation skills:

- **`playwright`** (preferred for repeatable checks): headless Chromium/Firefox/WebKit scripts that iterate `[1440×900, 768×1024, 390×844]`, capture PNG screenshots, run the DOM probe, and fail on `console.error` / `pageerror` / overflow.
- **`browser-harness`**: clean Chrome CDP session when reusable autonomous multi-step browser verification is required.
- **`agent-browser`**: shell-driven daemon-backed snapshots (`snapshot -i`) and screenshots via compact accessibility-tree refs.

If a page uses lazy-loaded or scroll-animated sections that leave blank regions in naive full-page screenshots, route capture mechanics to `stitched-full-page-capture`.

---

## 5. Auto-Fix Loop & Exit Criteria

1. Log every defect found per viewport with `(viewport, element/region, defect class, concrete fix)`.
2. Patch the root cause in **tokens or layout rules** (`tokens.css`, grid definitions, container queries, wrapping, padding, `min-width: 0` on flex/grid children) rather than applying fragile one-off negative margins.
3. Re-capture **every affected viewport** after each fix — a mobile tweak frequently regresses tablet or desktop alignment.
4. **Exit criteria**: Desktop `1440×900`, Tablet `768×1024`, and Mobile `390×844` all show `scrollWidth <= document.documentElement.clientWidth` and `scrollWidth <= expectedWidth` (`overflowX === 0`, never relying on `window.innerWidth`), zero broken media, zero unintended clipping, aligned grids/baselines, valid touch target sizing, clean console output, and readable contrast.
5. **Escalation threshold**: if the same layout defect survives **3 consecutive auto-fix iterations**, stop patching symptoms and escalate the root cause — systemic breakpoint/container architecture to `responsive-design`, or WCAG/ARIA/focus conformance issues to `web-accessibility`.

---

## 6. Localhost-Only & Zero-Secret-Leak Guardrails

- Capture **only** `http://localhost:<port>` or `http://127.0.0.1:<port>` preview servers started for the local project.
- Never point headless capture scripts at authenticated production apps, live customer data, or internal dashboards containing secrets, cookies, `.env` values, or API keys. Populate previews with synthetic seed data.
- Save temporary screenshots outside the tracked repository tree (e.g., `/tmp/visual-audit-*`) or in a `.gitignore`d path, inspect them, and remove scratch artifacts before committing.
- Never commit raw local filesystem paths, auth headers, or session cookies into test fixtures or `DESIGN.md`.
