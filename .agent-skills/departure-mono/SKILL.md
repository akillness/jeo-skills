---
name: departure-mono
description: >
  Operate rektdeckard/departure-mono (v1.500.0, dual-scope MIT AND OFL-1.1), the lo-fi monospaced
  pixel font inspired by early CLI/GUI interfaces and retro sci-fi displays. Use when installing
  Departure Mono via Homebrew (brew install font-departure-mono), Nix (pkgs.departure-mono), or
  release font files, configuring crisp pixel-grid @font-face sizing (11px or integer multiples
  of 11px), running pnpm run assemble (scripts/assemble.ts), or auditing dual licensing: root
  LICENSE is MIT for website/tooling while public/assets/LICENSE is SIL OFL-1.1 for the font
  software. Zero font binaries are vendored. Differentiate from flexoki (color palette) and
  design-system (token architecture). Triggers on: departure-mono, Departure Mono, pixel
  monospace font, rektdeckard/departure-mono.
allowed-tools: Read Glob Grep Bash
compatibility: Homebrew/Nix/manual font install; pnpm + Node.js for building the showcase site. Offline preflight runs in Python 3.10+.
license: MIT AND OFL-1.1
metadata:
  version: "1.0.0"
  source: https://github.com/rektdeckard/departure-mono
  upstream_commit: 75152a3f1e6dacdd248a6c397c97dbf27e33eea0
  pinned_at: "2026-12-23"
---

# Departure Mono (`rektdeckard/departure-mono`)

Source-pinned operator guide for `rektdeckard/departure-mono` (`v1.500.0`, dual-scope `MIT AND OFL-1.1`, commit `75152a3f1e6dacdd248a6c397c97dbf27e33eea0`). Covers installation, pixel-crisp web sizing, repo build scripts, and dual licensing boundaries. Zero font binaries, zip archives, or audio files are vendored in `jeo-skills`.

## When to use this skill

- Installing Departure Mono locally via Homebrew, Nix/NixOS, or official upstream release archives.
- Setting up `@font-face` rules on the web at integer multiples of the font's pixel grid (`11px`, `22px`, `33px`) for crisp rendering without blurry anti-aliasing.
- Running or inspecting the upstream showcase generator (`pnpm run assemble` via `scripts/assemble.ts`).
- Auditing the dual-scope license before embedding or redistributing font files (`MIT` tooling vs **`OFL-1.1`** font software).
- **Sibling Routing**:
  - Complementary inky color palette for retro/prose interfaces: `flexoki`
  - Shared typography scales and multi-brand tokens: `design-system`
  - General aesthetic font pairing guidance: `frontend-design`

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/departure-mono` to verify pinned SHA-256 digests in `references/source.json`.

2. **Enforce dual-scope `MIT AND OFL-1.1` licensing**:
   - Root `LICENSE` (`MIT`) covers the website and build tooling (`scripts/assemble.ts`, Vite app).
   - `public/assets/LICENSE` (**`OFL-1.1`**, SIL Open Font License Version 1.1, Copyright 2022–2024 Helena Zhang) covers the **font software itself**.
   - Preserve the copyright notice and `OFL-1.1` text when bundling font files, never sell the font software standalone, and respect Reserved Font Name rules if creating modified font versions.

3. **Install via a verified package manager or pinned release**:
   - macOS Homebrew: `brew install font-departure-mono`
   - Nix profile: `nix profile install github:NixOS/nixpkgs#departure-mono`
   - NixOS: add `pkgs.departure-mono` to `fonts.packages`.
   - For web self-hosting, download the specific release WOFF2/OTF from upstream instead of vendoring font binaries inside agent skill folders.

4. **Size on the pixel grid (`11px` multiples)**:
   - Render Departure Mono at `11px` or integer multiples (`22px`, `33px`, etc.) with `font-variant-numeric: tabular-nums` where alignment matters.
   - Avoid mixing fractional pixel sizes (`13px`, `15px`) that break crisp bitmap strokes, and pair it with a readable sans/serif body face for long paragraphs.

5. **Inspect or build the showcase site (optional)**:
   - Upstream uses `pnpm` (`package.json` `predev`/`prebuild` invoke `pnpm run assemble`, which runs `scripts/assemble.ts` to write `src/lib/charmap.json` from `./scripts/charlist.txt`).

## Examples

- **Web `@font-face` declaration using self-hosted WOFF2**:
  ```css
  @font-face {
    font-family: "Departure Mono";
    src: url("/fonts/DepartureMono-Regular.woff2") format("woff2");
    font-weight: 400;
    font-style: normal;
    font-display: swap;
  }

  .pixel-label {
    font-family: "Departure Mono", monospace;
    font-size: 11px; /* or 22px, 33px */
    line-height: 1.25;
  }
  ```
- **Verify a local `rektdeckard/departure-mono` checkout**:
  ```bash
  python3 scripts/preflight.py --repo /abs/path/to/departure-mono --json
  ```

## Best practices

- Never vendor `.otf`, `.woff2`, `.zip`, or `.mp3` files from `public/assets/` into `jeo-skills`.
- Use Departure Mono selectively for terminal labels, HUD readouts, timestamps, badges, and short headings — not dense multi-page prose.
- Keep `OFL-1.1` attribution intact alongside any redistributed font binary.

## References

- [references/upstream.md](references/upstream.md) — pinned commit metadata, dual `MIT` / `OFL-1.1` scope, install paths, and `assemble.ts` summary.
- [references/source.json](references/source.json) — SHA-256 digests and GitHub blob URLs for audited upstream files.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — authored routing, `OFL-1.1` licensing, pixel-grid sizing, and install eval scenarios.
