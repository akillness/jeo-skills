---
name: gggateway
description: >
  Operate GoldenglowMeow/GGGateway (AGPL-3.0), a native iOS 17+ (SwiftUI + XcodeGen) and Android 10+ (Kotlin + Jetpack Compose) local Google AI Studio API gateway converting on-device Google AI Studio web sessions into OpenAI (/v1/models, /v1/chat/completions) and Gemini (/v1beta/models/{model}:generateContent) endpoints on http://127.0.0.1:18080 with pg- model prefixes, multi-account scheduling, daily quota tracking, and optional Cloudflare Tunnel. Use when building iOS/Android packages (xcodegen/xcodebuild or ./gradlew :gateway:test :app:assembleDebug), configuring local client Base URLs, or troubleshooting WAA/Android WebView compatibility. Do not use for bridging local code repos over MCP (route to gembridge) or official multi-provider LLM API gateways (route to amrouter). Triggers on: gggateway, gg gateway, google ai studio mobile gateway, android ios gemini gateway, pg- model prefix.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream builds require macOS Xcode 16+ / XcodeGen (iOS) or JDK 17 / Android SDK 36 (Android).
license: AGPL-3.0
metadata:
  version: "1.0.0"
  source: https://github.com/GoldenglowMeow/GGGateway
  upstream_commit: b059548713a580670d6f0e64241d4364d598c784
  pinned_at: "2026-12-10"
---
# GG Gateway (`GoldenglowMeow/GGGateway`)

Source-pinned operator guide for `GoldenglowMeow/GGGateway` (`AGPL-3.0`, zero upstream code vendored), covering native iOS/Android builds, local OpenAI/Gemini endpoint wiring, security boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate GoldenglowMeow/GGGateway (AGPL-3.0), a native iOS 17+ (SwiftUI + XcodeGen) and Android 10+ (Kotlin + Jetpack Compose) local Google AI Studio API gateway converting on-device Google AI Studio web sessions into OpenAI (/v1/models, /v1/chat/completions) and Gemini (/v1beta/models/{model}:generateContent) endpoints on http://127.0.0.1:18080 with pg- model prefixes, multi-account scheduling, daily quota tracking, and optional Cloudflare Tunnel. Use when building iOS/Android packages (xcodegen/xcodebuild or ./gradlew :gateway:test :app:assembleDebug), configuring local client Base URLs, or troubleshooting WAA/Android WebView compatibility. Do not use for bridging local code repos over MCP (route to gembridge) or official multi-provider LLM API gateways (route to amrouter). Triggers on: gggateway, gg gateway, google ai studio mobile gateway, android ios gemini gateway, pg- model prefix.
- Boundary: Intended strictly for personal research and local dev testing — confirm compliance with Google AI Studio Terms of Service and local laws; keep listener on loopback (`127.0.0.1:18080`) by default and enforce API Key authentication before enabling LAN or Cloudflare Tunnel exposure; never log/commit Google cookies, API keys, or `ANDROID_KEYSTORE_*` credentials; respect `AGPL-3.0` copyleft; gate builds, sideloading, and tunnel exposure with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Verify platform build prerequisites before cloning `GoldenglowMeow/GGGateway`:**
   - iOS 17+: macOS, Xcode 16+, and `xcodegen` (`cd iOS && xcodegen generate --spec project.yml`, then `xcodebuild ...` with `CODE_SIGNING_ALLOWED=NO` for unsigned `.ipa`)
   - Android 10+: JDK 17, Android SDK 36, Build Tools 35.0.0 (`cd Android && ./gradlew :gateway:test :app:assembleDebug`)
3. **Configure clients against the local loopback listener (`http://127.0.0.1:18080`) using API Key auth (`Authorization: Bearer`, `x-api-key`, or `x-goog-api-key`):**
   - OpenAI-compatible Base URL: `http://<host>:18080/v1` (`GET /v1/models`, `POST /v1/chat/completions`)
   - Gemini-native Base URL: `http://<host>:18080` (`GET /v1beta/models`, `POST /v1beta/models/{model}:generateContent`)
   - Model IDs carry `pg-` prefix with optional `-minimal`, `-low`, `-medium`, `-high`, or `-xhigh` thinking suffixes
4. **Select lightweight WAA bridging (default) or full-page WebView hook fallback, and check Android WebView status (`adb shell dumpsys webviewupdate`) if `WEB_MESSAGE_LISTENER` is missing**
5. **Gate source builds, device installs/sideloading, LAN binding, and Cloudflare Named Tunnel exposure with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
