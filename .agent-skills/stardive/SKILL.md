---
name: stardive
description: >
  Operate DanielOu1208/stardive (Apache-2.0), a Swift voice-driven agent that runs directly on an iPhone (iOS 27+) via Xcode 27, XcodeGen, libusbmuxd/iproxy, and the vendored OpenMinis iCTRL UI-test runner, featuring early-start streaming actions, Dynamic Island live status with Stop, a 3-second risky-action countdown, Keychain-stored OpenRouter/Soniox keys, Recent taps diagnostics, and Mac-side Swift package tests (swift test). Use when building, signing, pairing, or testing Stardive for real-time voice control of an iPhone. Do not use for desktop/robot voice control (route to anydive), macOS/Windows/Linux desktop accessibility-tree automation (route to agent-desktop), or CI simulator/emulator QA suites (route to mobile-agent-testers). Triggers on: stardive, iphone voice agent, ios voice computer use, ictrl runner stardive, swift iphone automation.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream requires macOS with Xcode 27, XcodeGen, libusbmuxd (iproxy), and an iOS 27+ iPhone in Developer Mode (Swift package unit tests run on Mac without a phone).
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/DanielOu1208/stardive
  upstream_commit: 9b6167355567ea8e61b223c3ab4e98c788dea256
  pinned_at: "2026-12-19"
---
# Stardive (`DanielOu1208/stardive`)

Source-pinned operator guide for `DanielOu1208/stardive` (`Apache-2.0`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate DanielOu1208/stardive (Apache-2.0), a Swift voice-driven agent that runs directly on an iPhone (iOS 27+) via Xcode 27, XcodeGen, libusbmuxd/iproxy, and the vendored OpenMinis iCTRL UI-test runner, featuring early-start streaming actions, Dynamic Island live status with Stop, a 3-second risky-action countdown, Keychain-stored OpenRouter/Soniox keys, Recent taps diagnostics, and Mac-side Swift package tests (swift test). Use when building, signing, pairing, or testing Stardive for real-time voice control of an iPhone. Do not use for desktop/robot voice control (route to anydive), macOS/Windows/Linux desktop accessibility-tree automation (route to agent-desktop), or CI simulator/emulator QA suites (route to mobile-agent-testers). Triggers on: stardive, iphone voice agent, ios voice computer use, ictrl runner stardive, swift iphone automation.
- **License & Boundary**: `Apache-2.0` (including vendored OpenMinis `iCTRL` notice); keep zero upstream IPAs or Swift sources vendored in `jeo-skills`. A paired `iCTRL` runner grants full control of the phone — approve only self-initiated pairing requests with matching fingerprints, keep the 3-second risky-action countdown enabled, keep provider keys in iPhone Keychain (`Config/Local.xcconfig` untracked), and gate installs, `xcrun devicectl` runs, `iproxy` forwarding, and live sessions with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Check macOS prerequisites (`xcodegen`, `iproxy`, `xcrun`, `swift`) and run Mac-side unit tests (`cd Core/AgentLoop && swift test`) before touching a physical iPhone**
3. **Verify `SHA256SUMS` before signing release IPAs (`Stardive.ipa` + `iCTRLUITests-Runner.ipa`) with your own Apple account, and keep `Config/Local.xcconfig` untracked**
4. **Treat `iCTRL` pairing as full device control: confirm the iPhone UDID (`xcrun devicectl list devices`), match pairing fingerprints manually, and never approve unsolicited pairing prompts**
5. **Keep the default 3-second risky-action countdown enabled (do not toggle Skip action countdowns unattended), store OpenRouter/Soniox keys in iPhone Keychain, and note that audio, screenshots, and screen text leave the phone to selected providers (prompt-injection risk)**
6. **Gate `brew install xcodegen libusbmuxd`, `xcrun devicectl` app installs/launches, `iproxy` USB forwarding, and live Talk sessions with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
