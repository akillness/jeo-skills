---
name: pattern-craft
description: >
  Operate megh-bari/pattern-craft (MIT), the Next.js and Tailwind CSS gallery of 100+ modern
  background patterns and gradient snippets (patterncraft.store). Use when integrating layered
  radial/linear/grid/dot CSS background layers into React or Next.js JSX components with Tailwind
  CSS, running the showcase locally (next dev / next build), or verifying foreground contrast over
  patterned surfaces. Explicitly notes upstream delivers JSX (React/Next.js) + Tailwind CSS
  snippets only — no plain HTML or vanilla CSS snippet exports. Differentiate from paper-shaders
  (WebGL shader backgrounds), flexoki (color palette tokens), and design-system (shared token
  architecture). Triggers on: pattern-craft, patterncraft, Tailwind background patterns,
  megh-bari/pattern-craft.
allowed-tools: Read Glob Grep Bash
compatibility: React/Next.js project with Tailwind CSS and Node.js/npm. Offline preflight runs in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/megh-bari/pattern-craft
  upstream_commit: 1550af7903f50b4f19a1b44786f27ca01f3ef6ab
  pinned_at: "2026-12-23"
---

# Pattern Craft (`megh-bari/pattern-craft`)

Source-pinned operator guide for `megh-bari/pattern-craft` (`MIT`, commit `1550af7903f50b4f19a1b44786f27ca01f3ef6ab`). Covers the 100+ JSX + Tailwind CSS background pattern and gradient snippets and local Next.js preview app. Zero upstream snippet code or banner images are vendored in `jeo-skills`.

## When to use this skill

- Adding subtle geometric grid, dot-matrix, noise-free gradient, or layered radial background surfaces to React or Next.js sections using Tailwind CSS.
- Running the `pattern-craft` Next.js gallery locally to browse or inspect pattern categories (`src/data/`, `src/components/`).
- Translating a JSX + Tailwind background wrapper carefully into an existing app while keeping text contrast readable.
- **Format Caveat**: Upstream explicitly announces it **does not provide plain HTML or vanilla CSS snippets** — all upstream snippets are written for **JSX (React/Next.js) and Tailwind CSS**.
- **Sibling Routing**:
  - Animated WebGL shader backgrounds: `paper-shaders` and `threeui`
  - Warm ink/paper color palettes and CSS custom properties: `flexoki`
  - Shared semantic tokens and layout foundations: `design-system`
  - Full interactive component registries: `magicui` and `react-bits`

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/pattern-craft` to verify pinned SHA-256 digests in `references/source.json`.

2. **Confirm target stack compatibility (JSX + Tailwind CSS)**:
   - Verify the receiving app uses React/Next.js JSX and Tailwind CSS (upstream `components.json` uses shadcn `new-york` style, `rsc: true`, `tsx: true`, `src/app/globals.css`).
   - If the user asks for plain HTML or vanilla CSS, explain the upstream JSX + Tailwind restriction and explicitly adapt the inline `style` / background-image CSS only when requested.

3. **Keep background layers non-interactive and accessible**:
   - Place absolute-positioned pattern layers behind content with `pointer-events-none` and `z-0` / `-z-10` so links, buttons, and text selection remain unobstructed.
   - Verify WCAG text contrast across both the lightest and darkest regions of multi-stop gradients and check dark/light mode parity before shipping.

4. **Preview the upstream gallery locally (optional)**:
   - Inside an approved clone: `npm install && npm run dev` (`next dev`), and verify production compilation with `npm run lint && npm run build`.

## Examples

- **Verify a local `megh-bari/pattern-craft` checkout**:
  ```bash
  python3 scripts/preflight.py --repo /abs/path/to/pattern-craft --json
  ```
- **Typical layered wrapper pattern in React/Next.js + Tailwind**:
  ```tsx
  <div className="relative min-h-screen w-full overflow-hidden">
    <div
      aria-hidden="true"
      className="pointer-events-none absolute inset-0 z-0"
      style={{ backgroundImage: "radial-gradient(circle at 1px 1px, #d4d4d8 1px, transparent 0)", backgroundSize: "24px 24px" }}
    />
    <main className="relative z-10">{children}</main>
  </div>
  ```

## Best practices

- Add `aria-hidden="true"` and `pointer-events-none` to decorative background layers.
- Avoid combining busy high-contrast grid patterns directly under dense prose or data tables; lower opacity or use a solid reading scrim.
- Prefer pure CSS gradients over heavy canvas/WebGL shaders when a static subtle surface achieves the brief (route dynamic shader loops to `paper-shaders`).

## References

- [references/upstream.md](references/upstream.md) — pinned commit metadata, JSX/Tailwind format constraint, and Next.js scripts.
- [references/source.json](references/source.json) — SHA-256 digests and GitHub blob URLs for audited upstream files.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — authored routing, JSX/Tailwind constraint, and contrast/a11y eval scenarios.
