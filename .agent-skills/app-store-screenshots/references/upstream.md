# Upstream Provenance: `ParthJadhav/app-store-screenshots`

- **Repository**: <https://github.com/ParthJadhav/app-store-screenshots>
- **Homepage**: <https://www.parthjadhav.com/products/app-store-screenshots>
- **Branch**: `main`
- **Pinned Commit**: `6c45ef6368b3f818a30eaceeacc9153acddfec7d` (`2026-12-22T10:34:43Z`)
- **Pinned At**: `2026-12-23`
- **Verified License**: `MIT` (`LICENSE`)

## Key Upstream Surfaces

- `skills/app-store-screenshots/template/` — Next.js + shadcn connected-canvas screenshot editor
- `skills/app-store-screenshots/style-prompts.md` + `style-prompts/_QUALITY_BAR.md` — 18 named visual styles & sizing/contrast quality bar
- `skills/app-store-screenshots/copy-ideas.md` — headline copy formula library
- `skills/app-store-screenshots/iphone-duo.md` — iPhone Duo outer/inner pose specs (`1398x2034`, `2034x1398`, `2853x2007`, `2007x2853`)
- Supported stores: Apple App Store (iPhone, iPad, iPhone Duo, Vision Pro `3840x2160`, Apple TV, Apple Watch, CarPlay, creative assets `5244x2950` / `3840x1646` / `3:2`), Mac App Store (`2880x1800`, `2560x1600`, `1440x900`, `1280x800`), Google Play (Android phone, 7"/10" tablets, Feature Graphic `1024x500`).

## Security & Operational Caveats

- Audited via GitHub API on `2026-12-23`; zero IOCs, zero Unicode tag/BiDi characters, zero native binaries.
- `skills/app-store-screenshots/scripts/capture-iphone-duo.sh` uses `osascript` Accessibility UI automation against macOS `DeviceHub.app` (requires Xcode 27.1+) and invokes shell `eval` on `xcrun simctl launch` arguments. Audit, quote/validate inputs, and obtain user consent before running; never vendored here.

## Sibling Routing

- General prototypes & decks -> `open-design`
- Web UI direction & typography -> `frontend-design`, `design-taste-frontend`
- Launch films -> `cinetic`, `remotion-best-practices`
