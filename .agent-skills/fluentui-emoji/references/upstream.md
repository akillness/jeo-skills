# Upstream Provenance: `microsoft/fluentui-emoji`

- **Repository**: <https://github.com/microsoft/fluentui-emoji>
- **Branch**: `main`
- **Pinned Commit**: `1ffb34c752ecf5d402f04cfb4b392c77f57c54bc` (`2026-08-24T23:51:12Z`)
- **Pinned At**: `2026-12-23`
- **Verified License**: `MIT` (`LICENSE`)
- **Repository Size**: ~135 MB+ (1,000+ asset folders under `assets/`; **never** full-cloned or vendored here)

## Verified Directory & Schema (`scripts/check_assets.py`, `scripts/utils.py`)

- **Styles**: `3D`, `Color`, `Flat`, `High Contrast`
- **Groups**: `Objects`, `People & Body`, `Smileys & Emotion`, `Animals & Nature`, `Food & Drink`, `Symbols`, `Travel & Places`, `Activities`, `Flags`
- **Standard Emoji Layout** (no `unicodeSkintones`, e.g., `assets/Grinning face`, `assets/Abacus`):
  - `metadata.json`, `3D/`, `Color/`, `Flat/`, `High Contrast/`
- **Skin-Tone Emoji Layout** (`unicodeSkintones` present, e.g., `assets/Waving hand`):
  - `metadata.json`, `Default/`, `Light/`, `Medium-Light/`, `Medium/`, `Medium-Dark/`, `Dark/`
  - `High Contrast` appears **only** under `Default/`.

## Lightweight Retrieval Options

1. `git clone --filter=blob:none --no-checkout --sparse https://github.com/microsoft/fluentui-emoji.git` then `git sparse-checkout set "assets/<Emoji Name>"`
2. Pinned raw URL: `https://raw.githubusercontent.com/microsoft/fluentui-emoji/1ffb34c752ecf5d402f04cfb4b392c77f57c54bc/assets/<Name>/<Style>/<file>`
3. Pinned jsDelivr CDN: `https://cdn.jsdelivr.net/gh/microsoft/fluentui-emoji@1ffb34c752ecf5d402f04cfb4b392c77f57c54bc/assets/<Name>/<Style>/<file>`

## Security & Audit Notes

- Audited via GitHub API on `2026-12-23`; zero IOCs, zero Unicode tag/BiDi characters, zero vendored assets.

## Sibling Routing

- Animated SVG UI icon morphing -> `morphicons`
- Stock/generated imagery -> `unsplash-asset-images`, `aura-asset-images`
