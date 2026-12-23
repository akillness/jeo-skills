---
name: app-store-screenshots
description: >
  Operate ParthJadhav/app-store-screenshots (MIT), the Next.js and shadcn connected-canvas editor
  and agent skill for creating App Store, Mac App Store, visionOS, and Google Play marketing
  screenshots. Covers ad-first slide framing, connected vs isolated canvas exports, git-trackable
  app-store-screenshots.json state, 18 named visual styles (style-prompts.md + _QUALITY_BAR.md),
  Apple/Mac/Android/Play Store target sizes (iPhone, iPad, iPhone Duo, Vision Pro, Apple TV,
  Apple Watch, CarPlay, Mac 16:10, Play Store 1024x500 feature graphic), html-to-image PNG zip
  exports, and localization/RTL. Flags optional macOS capture-iphone-duo.sh security/ops caveat
  (Xcode 27.1+ DeviceHub, Accessibility permission for osascript, shell eval on launch args).
  Differentiate from open-design (general prototypes/decks) and frontend-design (web UI design).
  Triggers on: app-store-screenshots, App Store screenshots, Play Store screenshots,
  ParthJadhav/app-store-screenshots.
allowed-tools: Read Glob Grep Bash
compatibility: Node.js, npm/pnpm, and Next.js for the scaffolded screenshot editor; optional Xcode 27.1+ macOS only for iPhone Duo captures. Offline preflight runs in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/ParthJadhav/app-store-screenshots
  upstream_commit: 6c45ef6368b3f818a30eaceeacc9153acddfec7d
  pinned_at: "2026-12-23"
---

# App Store Screenshots (`ParthJadhav/app-store-screenshots`)

Source-pinned operator guide for `ParthJadhav/app-store-screenshots` (`MIT`, commit `6c45ef6368b3f818a30eaceeacc9153acddfec7d`). Covers the ad-first connected-canvas Next.js screenshot editor, 18 named style specs, target device sizes, and strict caveats for the optional macOS simulator capture script. Zero upstream template code or screenshot images are vendored in `jeo-skills`.

## When to use this skill

- Designing and exporting store-ready App Store, Mac App Store, visionOS, Apple Watch/TV/CarPlay, or Google Play marketing screenshots and feature graphics (`1024x500`).
- Structuring a git-trackable `app-store-screenshots.json` deck with connected cross-screen crops (or isolated mode for legacy decks), themes, Style Lab comparisons, and locale folders.
- Selecting one of the 18 named visual styles from upstream `style-prompts.md` (after reading `style-prompts/_QUALITY_BAR.md`).
- Auditing the optional macOS `capture-iphone-duo.sh` script before running simulator captures.
- **Sibling Routing**:
  - General UI prototypes, pitch decks, and design-system HTML/PDF/PPTX exports: `open-design`
  - Web UI visual direction, palette, and typography craft: `frontend-design` and `design-taste-frontend`
  - Playable app/game trailer videos: `cinetic` and `remotion-best-practices`

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/app-store-screenshots` to verify pinned SHA-256 digests in `references/source.json`.

2. **Treat screenshots as advertisements, not raw UI docs**:
   - Focus each slide on one core outcome, feeling, or pain point killed with big legible headlines and clean device framing.
   - Read upstream `skills/app-store-screenshots/style-prompts/_QUALITY_BAR.md` before choosing a deep style spec from `style-prompts.md`.

3. **Scaffold and configure decks inside the target app repo**:
   - Copy the pre-built Next.js + shadcn editor from upstream `skills/app-store-screenshots/template/` into an approved working directory, install dependencies with the project's package manager, and store deck state in `app-store-screenshots.json`.
   - Keep legacy decks in **isolated** mode until explicitly opting into **connected canvas** cross-screen crops.
   - Supported decks include iPhone, iPad, iPhone Duo (outer/inner portrait/landscape), App Store creative assets (`5244x2950`, `3840x1646`, `3:2`), Vision Pro (`3840x2160`), Apple TV, Apple Watch, CarPlay (in iPhone slot), Mac (`2880x1800`, `2560x1600`, `1440x900`, `1280x800`), Android phone/tablets, and Google Play Feature Graphic (`1024x500`).

4. **Handle localization, RTL, and exports**:
   - Configure per-locale copy and fonts via **More -> Languages...**; inspect RTL mirroring and font licensing before importing custom WOFF2/WOFF/TTF/OTF files.
   - Export organized PNG zips via `html-to-image` (active device, single screen, or multi-device bundle).

5. **Gate & audit optional `capture-iphone-duo.sh` (macOS only)**:
   - Upstream `skills/app-store-screenshots/scripts/capture-iphone-duo.sh` is **not** vendored in `jeo-skills`.
   - **Security/ops caveat**: It requires macOS **Xcode 27.1+** with `DeviceHub.app`, grants **Accessibility** control via `osascript` to click Device Hub toolbar buttons, and executes `eval` over `xcrun simctl launch` argument strings. Audit the script, quote/sanitize launch arguments strictly (never pass untrusted input), and obtain user approval before running it.

## Examples

- **Verify a local `ParthJadhav/app-store-screenshots` checkout**:
  ```bash
  python3 scripts/preflight.py --repo /abs/path/to/app-store-screenshots --json
  ```
- **Sparse-inspect upstream skill docs and style specs without cloning images**:
  ```bash
  git clone --filter=blob:none --no-checkout --sparse https://github.com/ParthJadhav/app-store-screenshots.git
  git -C app-store-screenshots checkout 6c45ef6368b3f818a30eaceeacc9153acddfec7d
  git -C app-store-screenshots sparse-checkout set skills/app-store-screenshots/style-prompts
  ```

## Best practices

- Never blindly execute `capture-iphone-duo.sh` on untrusted launch arguments or grant Accessibility permission without user consent.
- Check uploaded PNGs/JPEGs and font licenses before committing assets to `public/screenshots/uploaded/`.
- Keep `app-store-screenshots.json` tracked in git so tabs, agents, and reviewers detect disk revisions cleanly.

## References

- [references/upstream.md](references/upstream.md) — pinned commit metadata, device size matrix, style index, and `capture-iphone-duo.sh` caveats.
- [references/source.json](references/source.json) — SHA-256 digests and GitHub blob URLs for audited upstream files.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — authored routing, `capture-iphone-duo.sh` safety caveat, and export-mode eval scenarios.
