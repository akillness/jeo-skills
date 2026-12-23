---
name: fluentui-emoji
description: >
  Operate microsoft/fluentui-emoji (MIT), Microsoft's modern emoji artwork catalog (~135 MB+ asset
  repository) using targeted sparse-checkout, pinned raw GitHub URLs, or pinned jsDelivr CDN
  retrieval instead of cloning or vendoring bulk assets. Documents the verified asset layout
  (assets/<Emoji Name>/metadata.json, 4 styles: 3D, Color, Flat, High Contrast, and 6 skin-tone
  subfolders: Default, Light, Medium-Light, Medium, Medium-Dark, Dark with High Contrast only
  under Default/) plus scripts/check_assets.py and scripts/utils.py. Differentiate from morphicons
  (animated SVG UI icon morphing). Triggers on: fluentui-emoji, Fluent Emoji, Microsoft emoji
  assets, microsoft/fluentui-emoji.
allowed-tools: Read Glob Grep Bash
compatibility: git (sparse-checkout), curl/gh (single-file retrieval), or pinned CDN URLs. Offline preflight runs in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/microsoft/fluentui-emoji
  upstream_commit: 1ffb34c752ecf5d402f04cfb4b392c77f57c54bc
  pinned_at: "2026-12-23"
---

# Fluent UI Emoji (`microsoft/fluentui-emoji`)

Source-pinned operator guide for `microsoft/fluentui-emoji` (`MIT`, commit `1ffb34c752ecf5d402f04cfb4b392c77f57c54bc`). Designed explicitly to **avoid** full-cloning or vendoring the ~135 MB+ asset repository; retrieves only the specific emoji assets needed via `git sparse-checkout` or pinned CDN/raw URLs.

## When to use this skill

- Fetching individual Microsoft Fluent Emoji artwork (`3D`, `Color`, `Flat`, or `High Contrast` SVGs/PNGs) for UI, documentation, or product decks.
- Querying the verified `assets/<Emoji Name>/metadata.json` schema (`cldr`, `glyph`, `group`, `keywords`, `unicode`, optional `unicodeSkintones`).
- Validating a locally checked-out subset of emoji folders using upstream `scripts/check_assets.py` and `scripts/utils.py`.
- **Sibling Routing**:
  - Universal SVG UI icon morphing (`lucide`, `tabler`, etc.): `morphicons`
  - Animated UI components and sections: `magicui` and `react-bits`
  - Stock photography / generated hero imagery: `unsplash-asset-images` and `aura-asset-images`

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/fluentui-emoji` only for a local sparse or full checkout containing the listed files in `references/source.json`.

2. **Never full-clone or vendor bulk assets into a skill or app repo**:
   - Upstream `assets/` holds over 1,000 emoji directories (`~135 MB+`). Retrieve only the exact emoji folder(s) or individual files required.

3. **Follow the verified folder & skin-tone layout (`scripts/check_assets.py` & `scripts/utils.py`)**:
   - **Groups** (`scripts/utils.py`): `Objects`, `People & Body`, `Smileys & Emotion`, `Animals & Nature`, `Food & Drink`, `Symbols`, `Travel & Places`, `Activities`, `Flags`.
   - **Styles**: `3D`, `Color`, `Flat`, `High Contrast`.
   - **Metadata**: `assets/<Emoji Name>/metadata.json` contains `cldr`, `fromVersion`, `glyph`, `group`, `keywords`, `tts`, `unicode`, and optional `unicodeSkintones`.
   - **Skin-tone rule**: When `unicodeSkintones` is present (for example `assets/Waving hand`), style folders sit inside 6 subfolders: `Default`, `Light`, `Medium-Light`, `Medium`, `Medium-Dark`, `Dark`. **`High Contrast` exists only under `Default/`.** When `unicodeSkintones` is absent (for example `assets/Grinning face`, `assets/Abacus`), style folders sit directly under `assets/<Emoji Name>/`.

4. **Retrieve assets via sparse checkout or pinned URLs**:
   - **Git sparse checkout** (single emoji folder, minimal download):
     ```bash
     git clone --filter=blob:none --no-checkout --sparse https://github.com/microsoft/fluentui-emoji.git
     git -C fluentui-emoji checkout 1ffb34c752ecf5d402f04cfb4b392c77f57c54bc
     git -C fluentui-emoji sparse-checkout set "assets/Abacus"
     ```
   - **Pinned raw GitHub URL** (URL-encode spaces as `%20`):
     `https://raw.githubusercontent.com/microsoft/fluentui-emoji/1ffb34c752ecf5d402f04cfb4b392c77f57c54bc/assets/<Name>/<Style>/<file>`
   - **Pinned jsDelivr CDN** (for web apps without committing binaries):
     `https://cdn.jsdelivr.net/gh/microsoft/fluentui-emoji@1ffb34c752ecf5d402f04cfb4b392c77f57c54bc/assets/<Name>/<Style>/<file>`

5. **Preserve attribution & validate custom subsets**:
   - Preserve Microsoft's `MIT` `LICENSE` notice when bundling assets in a product.
   - Verify local asset directory structure with `python3 scripts/check_assets.py assets/` when contributing or transforming emoji folders.

## Examples

- **Fetch `assets/Abacus` metadata and folder list via GitHub CLI without cloning**:
  ```bash
  gh api "repos/microsoft/fluentui-emoji/contents/assets/Abacus?ref=1ffb34c752ecf5d402f04cfb4b392c77f57c54bc" --jq '.[].name'
  ```
- **Sparse-checkout a skin-tone emoji**:
  ```bash
  git clone --filter=blob:none --no-checkout --sparse https://github.com/microsoft/fluentui-emoji.git
  git -C fluentui-emoji checkout 1ffb34c752ecf5d402f04cfb4b392c77f57c54bc
  git -C fluentui-emoji sparse-checkout set "assets/Waving hand"
  ```

## Best practices

- Prefer `Flat` or `Color` SVGs for crisp scaling in UI badges and `3D` PNGs sparingly where raster depth fits the design.
- Pin the commit SHA (`1ffb34c752ecf5d402f04cfb4b392c77f57c54bc`) in CDN or raw URLs rather than floating `@main`.
- Always check `unicodeSkintones` before constructing a `High Contrast` path (`Default/High Contrast/` vs top-level `High Contrast/`).
- Set descriptive `alt` text (using `cldr` / `tts`) or `aria-hidden="true"` for decorative emoji.

## References

- [references/upstream.md](references/upstream.md) — pinned commit metadata, asset/style/skin-tone matrix, and retrieval patterns.
- [references/source.json](references/source.json) — SHA-256 digests and GitHub blob URLs for audited upstream metadata/scripts (no bulk assets).
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — authored routing, no-bulk-clone, skin-tone path, and CDN-pinning eval scenarios.
