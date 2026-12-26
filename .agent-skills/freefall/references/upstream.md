# Upstream Provenance: `walidboulanouar/freefall`

## Pinned Snapshot

- **Repository**: <https://github.com/walidboulanouar/freefall>
- **Default Branch**: `main`
- **Pinned Commit (`main` HEAD)**: `855d3eeb535fd69f07bb223c2dac695e5e71addf` (`2026-12-26T11:36:10Z` / `2026-12-26T12:36:10+01:00`, `"Safety fix: a missing confirmation now asks"`)
- **Source Manifest Version**: `0.3.1` (`pyproject.toml`, `src/freefall/__init__.py`, `clients/Cargo.toml`)
- **Latest GitHub Release**: `v0.3.2` (published `2026-12-26T12:23:46Z`, annotated tag `7320e58b49a5152670d36be346e3331d2e50d7d5`, commit `23c2f77a6c980ef8a0a006e224c8325723bce5bb`, diverged: `1` ahead / `18` behind `main` HEAD `855d3eeb`)
- **Pinned At**: `2026-12-26`
- **License**: `MIT` (`LICENSE`, 1,078 bytes — `Copyright (c) 2026 Freefall contributors`)
- **Additional Terms**:
  - Optional on-device ONNX STT models (not bundled; pinned by Hugging Face revision and SHA-256 in `src/freefall/audio/local_speech.py`): NVIDIA Parakeet/Canary (`CC-BY-4.0`), OpenAI Whisper (`MIT`), ONNX exports by `istupakov` and `onnx-community`.
  - Optional Dexter-1 0.8B pointer lane (not bundled): `Apache-2.0` (Steelman Labs).
  - Rust client dependencies (`clients/deny.toml`): `MIT`, `Apache-2.0`, `Unicode-3.0`, `Unlicense`, `IJG` only; `crates.io` registry only, zero git dependencies.
- **Vendoring Policy**: Zero upstream source code, binaries, models, or assets are vendored into `jeo-skills`.

## Architecture Summary

- **Python Brain (`src/freefall/`, Python >=3.11)**: thin HTTP/WebSocket clients (zero vendor SDKs), exact dependency pins in `pyproject.toml`, streaming line-by-line command planner, safety gate (`src/freefall/safety/gate.py`), local-only `0o600` JSONL telemetry (`src/freefall/telemetry.py`), MCP server (`src/freefall/mcp/__init__.py`), and WebSocket session server (`freefall serve`). Optional extras: `voice` (`sounddevice==0.5.6`) and `local-stt` (`onnx-asr==0.13.0`, `onnxruntime==1.23.2`, Python 3.12–3.13 only).
- **Native macOS App (`app/`, Swift 6 / macOS 14+ Apple silicon)**: Command Line Tools only (no Xcode required). Targets: `FreefallCore`, `FreefallClient`, `FreefallApp` (menu-bar app + on-screen companion + Keychain key storage), `freefall-client` (headless CLI/CI client), and `FixtureApp` (local test harness).
- **Cross-Platform Rust Clients & Parity Crates (`clients/`, pinned toolchain `1.98.1`, `Cargo.lock`)**: `protocol`, `core`, `windows` (preview MSI, unsigned), `linux` (preview AppImage, X11/Wayland, unsigned), plus Rust ports of the safety gate (`brain/gate`), line parser (`brain/lines`), and regex compat (`brain/pycompat`) checked against Python fixtures.
- **Wire Protocol (`protocol/freefall-protocol.v1.json`)**: JSON Schema validated in CI across Python, Swift, and Rust.

## CLI, MCP, Providers, Deciders, STT, and Modes

| Surface | Key Entries | Notes |
|---|---|---|
| CLI (`src/freefall/cli.py`) | `run`, `doctor`, `models`, `replay`, `bench`, `serve`, `speech-model`, `mcp`, `notes` | `run` stays dry-run without `--live`; `doctor --ping` sends billable requests |
| MCP (`freefall mcp`) | `freefall_observe`, `freefall_run_task`, `freefall_task_status`, `freefall_tasks`, `freefall_act` (<=12 lines), `freefall_point`, `freefall_decide`, `freefall_stop`, `freefall_set_mode` | stdio default; HTTP restricted to `127.0.0.1:PORT` with `FREEFALL_MCP_TOKEN` (>=32 printable ASCII chars, no spaces) |
| Planners (`--provider`) | `openai:`, `openai-realtime:`, `anthropic:`, `gemini:`, `gemini-live:`, `gemini-computer-use:`, `openrouter:`, `deepseek:`, `ollama:`, `lmstudio:`, `vllm:`, `openai-compatible:`, `chatgpt:`, `fake:demo` | `chatgpt:` runs locked-down local `codex` CLI; `fake:demo` is dry-run/guide only |
| Deciders (`--decider`) | `openai:gpt-6-luna`, `structured:<provider>`, `jev`, `jev:openrouter:typesafe/jev-1.14`, `nemotron`, `local` | `nemotron` defaults to loopback `127.0.0.1:8000/v1` (text only) |
| STT (`--stt`) | `openai:gpt-4o-mini-transcribe`, `deepseek:asr`, `gemini:<model>`, `whisper-local` (`127.0.0.1:8178/v1`), `parakeet:v3`, `canary:180m-flash`, `whisper:small`, `whisper:turbo` | Local STT disables Live mode; `whisper-local` refuses non-loopback hosts, redirects, and proxies |
| App Modes | `Dry-run`, `Background` (default), `Drive` (opt-in), `Guide` (draw-only) | Double-Esc within 1 s stops actions and releases held keys in every mode |

## Security & Privacy Boundaries

- **Official links vs look-alikes**: official downloads come exclusively from `https://github.com/walidboulanouar/freefall/releases` and docs from `https://freefall.run`. Upstream disavows `freefall.site`, `freefall.sh`, `freefallcheck.com`, and `github.com/hawerjamon/freefall`.
- **Verification**: every release ships `SHA256SUMS`, `freefall-sbom.spdx.json`, and GitHub build provenance attestations (`gh attestation verify`). Installers are not yet Apple Developer ID signed/notarized (macOS) or code-signed (Windows/Linux).
- **Updater (`src/freefall/update.py`)**: HTTPS-only GitHub hosts, Ed25519 signature verification against `update_keys.json`. Currently `update_keys.json` has `"keys": []`, so automated updates fail closed.
- **Untrusted repo config (`src/freefall/config.py`)**: `CWD_CONFIG_UNTRUSTED` blocks `./freefall.toml` from setting `base_urls`, `keys`, `key_envs`, `decider`, `allowed_providers`, `allowed_deciders`, `risk_*`, `confirmations`, `drive_allowed`, `pointer`, `dexter_url`, `codex_bin`, `provider`, `stt`, `live_provider`, `grounder`, `data_dir`, `runs_dir`, `log_sessions`, `display`, `app_notes`, and `reasoning_effort`.
- **Local signing identity (`app/scripts/local-identity.sh`)**: `make app` defaults to `FREEFALL_SIGNING=stable`, creating `~/Library/Keychains/freefall-signing.keychain-db` and a mode-`600` password file at `~/Library/Application Support/Freefall/signing-keychain.pass`. Use `make app-adhoc` to skip it or `make forget-signing` to remove it.
- **Telemetry & typed text**: zero remote telemetry; `runs/*.jsonl` is owner-only `0o600` with typed text scrubbed (`[typed N chars: kind]`), though raw user request titles remain in logs.
- **Password blackout gaps**: desktop password manager blackout covers 1Password, Bitwarden, KeePassXC, Dashlane, LastPass, Proton Pass, and OS password windows on macOS and Linux X11/Windows, **not** browser extension popups, web vaults, Linux Wayland, or CLI `mss` fallback. Chromium AX masking is best-effort.
- **`chatgpt:` Codex isolation (`src/freefall/providers/chatgpt.py`)**: validates ownership/permissions of `codex`, disables shell/apps/plugins/browser/web search/sub-agents/MCP servers, runs read-only ephemeral threads, exposes only `freefall_commands`, and never reads Codex credentials.

## Security Audit Summary (`855d3eeb`, 1,155 Files)

- **Verdict**: CLEAN — **0 findings** from `scripts/security-lint-skills.py` and **0 genuine security blockers** across all 1,155 files (`1,118` text, `37` binary).
- **IOC / Exfil / Control Checks**: `0` LeaderboardCoup IOCs, `0` Telegram/Discord/Slack/webhook endpoints, `0` SSH/AWS/browser-cookie/wallet exfiltration, `0` hidden Unicode Tag/BiDi controls in non-test files, `0` native OS binaries.
- **Binary Inventory (37 files)**: `21` visual assets (`17` PNG/JPG/GIF in `assets/` and `docs/`, `1` `app/Resources/AppIcon.icns`, `1` `clients/core/fixtures/frame.jpg`, plus docs copies) and `16` 16kHz PCM `.wav` voice fixtures under `tests/fixtures/`.
- **Reviewed Benign Hits**:
  - `docs/install.sh` and `README.md`: official checksum-verified installer script using `xattr -dr com.apple.quarantine` on `Freefall.app` only after SHA-256 verification (this operator skill still directs users to manual checksum + attestation verification rather than pipe-to-shell).
  - `clients/brain/gate/src/deny.rs`, `src/freefall/safety/gate.py`, `src/freefall/decide/local.py`, `clients/brain/gate/tests/fixtures/*.json`: defensive deny regexes, `INVISIBLE_MARKS` stripping, and adversarial test cases containing shell/invisible-character strings.
  - `.github/workflows/release.yml`: ephemeral CI signing keychain created and deleted within `$RUNNER_TEMP`.
  - `src/freefall/cli.py`: `security find-generic-password` without `-g`/`-w` (attribute presence check only).
  - `src/freefall/update.py`, `src/freefall/audio/stt.py`, `src/freefall/config.py`: strict loopback/HTTPS validation and `trust_env=False` / proxy bypass for local services.

## Overlap Disambiguation

| Tool / Skill | Scope & Runtime | When to Prefer |
|---|---|---|
| `freefall` | Model-agnostic voice + continuous screen desktop agent (native Swift 6 macOS app, Rust Windows/Linux previews, Python brain, parity safety gate, local STT, local MCP) | Interactive voice/screen control on macOS 14+ Apple silicon with any LLM, Private mode, Background AX control, or local MCP |
| `anydive` | Desktop, AndroidWorld, and simulated robotics (LIBERO/RoboDojo/ROSWorld on Isaac Sim 5.1) interruptible voice-agent framework | Unified CUA/RUA benchmarks or Isaac Sim robot-use workflows |
| `stardive` | On-device iPhone (iOS 27+) Swift voice agent using paired OpenMinis iCTRL UI-test runner | Real-time voice automation on a physical iPhone |
| `agent-desktop` | Headless OS accessibility-tree JSON-ref CLI and C library across macOS/Windows/Linux | Deterministic ref-based native app automation without streaming screen/voice planners |
| `typesafe-computer-use` | OCR + accessibility automation gated by a TypeSafe decision step | Deterministic OCR/AX workflows coupled to TypeSafe |
| `agent-s` | Screenshot-turn PyAutoGUI computer-use framework | Cross-platform screenshot-turn GUI agent experiments |
