# Stardive Upstream Reference

- **Repository**: <https://github.com/DanielOu1208/stardive>
- **Pinned Commit**: `9b6167355567ea8e61b223c3ab4e98c788dea256` (`2026-12-19`)
- **License**: `Apache-2.0`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Repository: `git clone https://github.com/DanielOu1208/stardive.git`
- Mac tools: `brew install xcodegen libusbmuxd` (requires Xcode 27 and iOS 27+ iPhone with Developer Mode)
- Release IPAs: download both `Stardive.ipa` and `iCTRLUITests-Runner.ipa`, verify `SHA256SUMS`, and sign with your own Apple account
- Phone-free test: `cd Core/AgentLoop && swift test`

## Key Architecture & Concepts

- **On-Device Voice Agent**: Runs directly on iPhone with Dynamic Island Live Activity (transcript, status, Stop) and streaming action execution (`tap`, `type`, `open`).
- **Paired `iCTRL` Runner**: Uses vendored OpenMinis `iCTRL` (Apache-2.0, modified for grouped taps/text entry) forwarded over USB (`iproxy` ports `8200`/`8201`) to read the screen and inject touch input.
- **Model & Speech Split**: Actions run via OpenRouter (Automatic: DeepSeek V4.1 Flash with GPT-6.1 Terra fallback); voice input uses Soniox Realtime, Apple Speech, or OpenRouter STT/Realtime.
- **Boundaries**: Route desktop/robot voice control to `anydive`, macOS/Windows/Linux accessibility-tree automation to `agent-desktop`, and CI simulator/emulator QA to `mobile-agent-testers`.
