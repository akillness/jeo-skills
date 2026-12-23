---
name: magicui
description: >
  Operate magicuidesign/magicui (MIT), the React, Next.js, and Tailwind animated UI component
  library distributed through the shadcn @magicui registry (https://magicui.design/r/{name}.json),
  MCP server, llms.txt index, and upstream skills/magic-ui guide. Use when selecting, previewing,
  installing with local pnpm exec shadcn or pinned npx shadcn@4.24.1, customizing animated sections
  (marquee, globe, blur-fade, bento-grid, shiny-button), enforcing Ultracite/Biome a11y rules, or
  building registry entries via pnpm build:registry. Differentiate from react-bits (MIT + Commons
  Clause via jsrepo), motion-primitives (Framer Motion primitives), and shadcn-ui (base accessible
  primitives). Note paid Magic UI Pro templates are outside this MIT repo. Triggers on: magicui,
  magic-ui, @magicui registry, magicuidesign/magicui.
allowed-tools: Read Glob Grep Bash
compatibility: React/Next.js project with Tailwind CSS and Node.js 22+ / pnpm 9+ for repo work. Offline preflight runs in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/magicuidesign/magicui
  upstream_commit: 137127801e6eae71132d01ab01d915aa0e68e9ad
  pinned_at: "2026-12-23"
---

# Magic UI (`magicuidesign/magicui`)

Source-pinned operator guide for `magicuidesign/magicui` (`MIT`, commit `137127801e6eae71132d01ab01d915aa0e68e9ad`). Covers the free open-source shadcn `@magicui` registry, MCP integration, `AGENTS.md` Ultracite/Biome accessibility contract, and contributor workflow. Zero upstream component source code is vendored in `jeo-skills`.

## When to use this skill

- Adding or customizing Magic UI animated components (`marquee`, `globe`, `blur-fade`, `bento-grid`, `shiny-button`, etc.) in a React or Next.js + Tailwind app.
- Configuring the `@magicui` namespace inside `components.json` or inspecting `registry.json` / `llms.txt` before installing components.
- Running the official Magic UI MCP server or auditing component accessibility rules from upstream `AGENTS.md`.
- Contributing new components to a local clone of `magicuidesign/magicui` using `pnpm build:registry` and `pnpm check`.
- **Sibling Routing**:
  - Base accessible Radix/Tailwind primitives (`Button`, `Dialog`, `Table`): `shadcn-ui`
  - Animated JS/TS/CSS/Tailwind components via jsrepo (`MIT + Commons Clause`): `react-bits`
  - Small composable Framer Motion transitions and scroll primitives: `motion-primitives`
  - Scroll-driven cinematic landing pages and scrubbing video: `scroll-craft`
  - Three.js/WebGL Community components: `threeui`
  - **License/Tier Boundary**: Root `LICENSE.md` is `MIT` for the open-source registry and site. Separate commercial Magic UI Pro templates are outside this repository and are not covered by MIT.

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/magicui` to verify the audited upstream files against SHA-256 digests in `references/source.json`.

2. **Check prerequisites and avoid unpinned runners**:
   - Confirm the target project uses React/Next.js with Tailwind CSS and a initialized `components.json`.
   - Prefer the project's local binary (`pnpm exec shadcn` or `npx --no-install shadcn`) when already installed. When bootstrapping outside a lockfile, use an explicit pinned version (such as `npx shadcn@4.24.1 init`) rather than unpinned package flags.

3. **Register `@magicui` and preview before installing**:
   - Add the registry entry to `components.json`:
     ```json
     {
       "registries": {
         "@magicui": "https://magicui.design/r/{name}.json"
       }
     }
     ```
   - Inspect target files and avoid stacking excessive high-motion effects in a single viewport. Add components selectively (`pnpm exec shadcn add @magicui/blur-fade`) and honor `prefers-reduced-motion`.

4. **Apply Ultracite/Biome accessibility checks (`AGENTS.md`)**:
   - Keep explicit `type` attributes on `<button>`, meaningful `alt` text (avoid generic "image"/"picture"/"photo"), `<title>` on standalone SVGs, keyboard handlers alongside `onClick`, focus/blur parity alongside hover handlers, and no `aria-hidden="true"` on focusable elements or `<marquee>`/`<blink>` HTML tags.

5. **Contribute inside a local clone (when modifying Magic UI itself)**:
   - Upstream requires Node 22 (`.nvmrc`) and pnpm 9 (`preinstall` enforces `only-allow pnpm`).
   - Run `pnpm i`, `pnpm dev`, `pnpm build:registry`, and `pnpm check` (`lint`, `typecheck`, `format:check`, `registry-deps:check`).

## Examples

- **Initialize shadcn with a pinned CLI and add one component**:
  ```bash
  npx shadcn@4.24.1 init
  pnpm exec shadcn add @magicui/marquee
  ```
- **Verify a local `magicuidesign/magicui` checkout**:
  ```bash
  python3 scripts/preflight.py --repo /abs/path/to/magicui --json
  ```

## Best practices

- Treat Magic UI effects as selective focal accents; pair them with `shadcn-ui` primitives for forms, dialogs, and dense data views.
- Pin `shadcn` versions or run the local lockfile binary; never run remote pipe-to-shell scripts or unpinned package auto-installers.
- Keep `MIT` open-source registry usage separate from paid Magic UI Pro assets.
- Test motion-heavy components (`globe`, `marquee`, particles) on mobile viewports and under `prefers-reduced-motion: reduce`.

## References

- [references/upstream.md](references/upstream.md) — pinned commit metadata, registry/MCP pointers, contributor scripts, and license/tier boundary.
- [references/source.json](references/source.json) — SHA-256 digests and GitHub blob URLs for audited upstream files.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — authored routing, registry safety, and license-boundary eval scenarios.
