# Upstream Provenance: `GoldenglowMeow/GGGateway`

- **Repository**: <https://github.com/GoldenglowMeow/GGGateway>
- **Pinned Commit**: `b059548713a580670d6f0e64241d4364d598c784` (`2026-12-08`)
- **License**: `AGPL-3.0` (this skill provides original source-pinned operator guidance only; zero upstream AGPL source code is vendored)
- **Primary Interface**: `hybrid`

## Installation & Setup Channels

- Prebuilt mobile releases: GitHub Releases unsigned `.ipa` (iOS 17.0+ via SideStore/Sideloadly/AltStore) and signed `.apk` (Android 10+ / API 29+)
- iOS source build (macOS + Xcode 16+ + XcodeGen): `cd iOS && xcodegen generate --spec project.yml`, then `xcodebuild -project GGGateway.xcodeproj -scheme GGGateway -configuration Release -sdk iphoneos ...`
- Android source build (JDK 17 + Android SDK 36 + Build Tools 35.0.0): `cd Android && ./gradlew :gateway:test :app:assembleDebug`

## Key Architecture & Concepts

- **Dual-Protocol Local Gateway (`127.0.0.1:18080`)**: Serves OpenAI (`/v1/models`, `/v1/chat/completions`) and Gemini native (`/v1beta/models/{model}:generateContent`, `:streamGenerateContent`) endpoints with `pg-` model IDs and `-minimal`/`-low`/`-medium`/`-high`/`-xhigh` thinking suffixes.
- **Dual Signing & Multi-Account Pool**: Lightweight WAA bridge (default) plus full-page WebView hook fallback, sticky/round-robin scheduling, Pacific-midnight daily quota tracking, mobile background keepalive, and optional built-in Cloudflare Named Tunnel (requires API Key).
- **Boundaries**: Personal learning/research/local dev use subject to Google AI Studio ToS; keep loopback-only by default, never expose cookies/keys/keystores, respect AGPL-3.0 copyleft, and gate builds, device installs, and tunnel exposure with explicit user confirmation.
