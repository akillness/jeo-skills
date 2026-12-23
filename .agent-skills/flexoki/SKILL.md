---
name: flexoki
description: >
  Operate kepano/flexoki (MIT), Steph Ango's warm inky color scheme for prose, reading interfaces,
  and code editors inspired by analog printing inks and paper. Use when adopting Flexoki's
  paper/ink base tokens (--flexoki-paper #FFFCF0, --flexoki-black #100F0F, neutral 50-950 scale)
  and 8 accent ramps (red, orange, yellow, green, cyan, blue, purple, magenta), loading
  css/flexoki.css, locating official editor/terminal ports (Alacritty, Ghostty built-in, iTerm2,
  Kitty, Helix, VS Code, Vim, Obsidian, Zed), or running _generators TypeScript builds.
  Differentiate from design-system (full token/component governance) and pattern-craft (CSS
  background patterns). Triggers on: flexoki, kepano/flexoki, inky color scheme, stephango
  flexoki.
allowed-tools: Read Glob Grep Bash
compatibility: CSS/token consumers need no runtime; _generators requires Node.js/npm and TypeScript. Offline preflight runs in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/kepano/flexoki
  upstream_commit: 8d723bac4a9ac46adfdf99d42155286977aac72a
  pinned_at: "2026-12-23"
---

# Flexoki (`kepano/flexoki`)

Source-pinned operator guide for `kepano/flexoki` (`MIT`, commit `8d723bac4a9ac46adfdf99d42155286977aac72a`). Covers the warm inky paper-and-ink color palette, `css/flexoki.css` custom properties, `_generators/` builder, and official app/editor/terminal ports. Zero upstream theme bundles or images are vendored in `jeo-skills`.

## When to use this skill

- Applying a calm, high-legibility light/dark color scheme for documentation sites, blogs, prose readers, notes apps, or code UIs using Flexoki tokens.
- Pulling canonical CSS variables from `css/flexoki.css` (paper `#FFFCF0`, ink `#100F0F`, 50–950 neutral steps, and 8 accent ramps: `red`, `orange`, `yellow`, `green`, `cyan`, `blue`, `purple`, `magenta`).
- Selecting official upstream ports for terminals and editors (Alacritty, Ghostty built-in, iTerm2, Kitty, Helix, IntelliJ, Sublime Text, VS Code, Vim, Obsidian, Zed, tmux, Slack, etc.).
- Building derived theme outputs from `_generators/` (`npm i && npm run build`).
- **Sibling Routing**:
  - Full semantic design-system token architecture and component APIs: `design-system`
  - Layered CSS/Tailwind background gradients and grids: `pattern-craft`
  - Palette/style discovery across arbitrary aesthetics: `ui-ux-pro-max`

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/flexoki` to verify pinned SHA-256 digests in `references/source.json`.

2. **Map Flexoki base and accent ramps semantically**:
   - Do not scatter raw hex values through components; load `css/flexoki.css` or alias Flexoki custom properties into semantic tokens (`--bg`, `--bg-2`, `--tx`, `--tx-2`, `--ui`, `--accent`):
     - Light surface: `--flexoki-paper` (`#FFFCF0`), base neutrals `50`–`200`.
     - Dark surface: `--flexoki-black` (`#100F0F`), `--flexoki-950` (`#1C1B1A`), `--flexoki-900` (`#282726`).
     - Accents: `red`, `orange`, `yellow`, `green`, `cyan`, `blue`, `purple`, `magenta` across `50`–`950` steps (note lighter ramps like `yellow-400` need dark ink or deeper stops `600`/`700` for WCAG text contrast on paper).

3. **Locate official ports before rebuilding**:
   - Check the repo's top-level port folders (`alacritty/`, `css/`, `fish/`, `fzf/`, `helix/`, `intellij/`, `iterm2/`, `kitty/`, `slack/`, `tmux/`, `vscode/`, `zed/`, etc.) and note Ghostty ships Flexoki built-in.
   - Note `zed/LICENSE` carries its own identical MIT copy alongside root `LICENSE`.

4. **Verify contrast and regenerate themes when needed**:
   - Validate foreground/background pairs against WCAG AA (`>= 4.5:1` for body text, `>= 3:1` for large text and UI borders) across both light (`paper`) and dark (`black`/`950`) modes.
   - Run `npm i && npm run build` inside `_generators/` only when regenerating theme outputs from a local clone.

## Examples

- **Retrieve only `css/flexoki.css` without cloning the entire multi-port repository**:
  ```bash
  git clone --filter=blob:none --no-checkout --sparse https://github.com/kepano/flexoki.git
  git -C flexoki checkout 8d723bac4a9ac46adfdf99d42155286977aac72a
  git -C flexoki sparse-checkout set css
  ```
- **Verify a local `kepano/flexoki` checkout**:
  ```bash
  python3 scripts/preflight.py --repo /abs/path/to/flexoki --json
  ```

## Best practices

- Alias raw `--flexoki-*` palette values to semantic surface/text/border variables so light/dark mode flips cleanly.
- Test yellow/orange/cyan accents on `#FFFCF0` paper for readability instead of assuming every `400` stop clears WCAG contrast.
- Combine Flexoki palettes with `departure-mono` or crisp prose typography when building technical reader UIs.

## References

- [references/upstream.md](references/upstream.md) — pinned commit metadata, base/accent palette summary, port directories, and generator scripts.
- [references/source.json](references/source.json) — SHA-256 digests and GitHub blob URLs for audited upstream files.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — authored routing, semantic mapping, contrast, and port-lookup eval scenarios.
