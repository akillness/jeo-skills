---
name: freefall
description: >
  Operate walidboulanouar/freefall (MIT, source 0.3.1 at 855d3eeb, latest release v0.3.2), the
  open-source model-agnostic voice-and-screen desktop agent for macOS 14+ Apple silicon (native
  Swift 6 menu-bar app) plus Windows and Linux preview Rust clients, Python WebSocket brain,
  Python/Rust parity safety gate, local ONNX and whisper-local STT, and local MCP server (freefall
  mcp). Use when installing or verifying official Freefall releases (SHA256SUMS and gh attestation
  verify), building from source (make app, make brain-only), configuring providers/deciders/Private
  mode/local STT, or integrating freefall_observe/run_task/act/decide/point MCP tools. Differentiate
  from anydive (desktop/Android/Isaac Sim RUA benchmarks), stardive (iPhone iOS 27+ iCTRL voice
  agent), agent-desktop (headless accessibility-tree CLI/C library), typesafe-computer-use, and
  agent-s. Triggers on: freefall, walidboulanouar/freefall, freefall mcp, freefall serve, freefall
  doctor, open-source skydive alternative.
allowed-tools: Read Glob Grep Bash
compatibility: Offline preflight runs in Python 3.10+. Upstream Python brain requires Python >=3.11 (3.12 or 3.13 for local-stt ONNX wheels), macOS 14+ Apple silicon with Command Line Tools (Swift 6) for Freefall.app, and pinned Rust 1.98.1 for Windows/Linux preview clients.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/walidboulanouar/freefall
  upstream_commit: 855d3eeb535fd69f07bb223c2dac695e5e71addf
  pinned_at: "2026-12-26"
---

# Freefall (`walidboulanouar/freefall`)

Source-pinned operator guide for `walidboulanouar/freefall` (`MIT`, source manifests `0.3.1` at `main` HEAD `855d3eeb535fd69f07bb223c2dac695e5e71addf`, `2026-12-26T11:36:10Z`; latest GitHub Release `v0.3.2` points to diverged commit `23c2f77a6c980ef8a0a006e224c8325723bce5bb`). Zero upstream source code, binaries, models, or assets are vendored into `jeo-skills`.

## When to use this skill

- **Verified installation and source builds**: verify official release downloads (`Freefall-macOS.dmg`, `Freefall-windows-x64.msi`, `Freefall-linux-x86_64.AppImage`) against `SHA256SUMS` and GitHub build provenance attestations, or build from the pinned commit (`make app`, `make app-adhoc`, `make brain-only`).
- **Voice-and-screen desktop agent configuration**: select `vendor:model` planner providers (`openai:`, `anthropic:`, `gemini:`, `openrouter:`, `deepseek:`, `ollama:`, `lmstudio:`, `vllm:`, `openai-compatible:`, `chatgpt:`), fast decision backends (`openai:gpt-6-luna`, `structured:`, `jev`, `nemotron`, `local`), Private mode (single target app), or local STT (`parakeet:v3`, `canary:180m-flash`, `whisper:small`, `whisper:turbo`, or loopback `whisper-local`).
- **Safety, diagnostics, and local MCP integration**: run `freefall doctor`, inspect `~/Library/Application Support/Freefall/readiness.json`, audit safety modes (`Dry-run`, `Background`, `Drive`, `Guide`), or wire `freefall mcp` over stdio or loopback bearer-authenticated HTTP (`127.0.0.1:8766`).
- **Sibling & Overlap Disambiguation**:
  - `anydive`: desktop, AndroidWorld, and Isaac Sim 5.1 robot-use (LIBERO/RoboDojo/ROSWorld) interruptible voice-agent framework and benchmarks.
  - `stardive`: Swift voice-driven agent running directly on iPhone (iOS 27+) via a paired OpenMinis iCTRL runner.
  - `agent-desktop`: OS accessibility-tree JSON-ref CLI and C library without a voice/screen streaming planner loop.
  - `typesafe-computer-use`: deterministic OCR and accessibility automation paired with a TypeSafe decision step.
  - `agent-s`: screenshot-turn PyAutoGUI computer-use framework without Freefall's continuous frame streaming and native macOS Swift 6 companion app.

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/nonsymlink/path/to/freefall` to verify all 12 pinned upstream SHA-256 digests in `references/source.json` (`runtime_verified=false`). On macOS, pass canonical `/private/tmp/...` paths rather than `/tmp/...`.

2. **Use official sources only and avoid remote pipe-to-shell installers**:
   - Accept downloads only from `https://github.com/walidboulanouar/freefall/releases` and documentation at `https://freefall.run`. Reject look-alike domains and repos explicitly disavowed upstream (`freefall.site`, `freefall.sh`, `freefallcheck.com`, `github.com/hawerjamon/freefall`).
   - Do **not** execute remote pipe-to-shell installers. Download release artifacts manually alongside `SHA256SUMS` from the same release, verify hashes (`shasum -a 256 -c --ignore-missing SHA256SUMS` on macOS or `sha256sum -c --ignore-missing SHA256SUMS` on Linux), and verify provenance with `gh attestation verify`.
   - For source builds, clone cleanly, checkout the audited commit `855d3eeb535fd69f07bb223c2dac695e5e71addf` (or tag `v0.3.2` after reviewing its diff), and run `make app` or `make brain-only`. Note that built-in `update.py` ships with an empty `update_keys.json` (`"keys": []`) and therefore fails closed until signing keys are populated upstream.

3. **Respect platform, signing, and OS permission boundaries**:
   - **Platform support**: `Freefall.app` / `Freefall-macOS.dmg` require macOS 14+ on **Apple silicon** (Intel Macs are unsupported because `cryptography==51.0.1` lacks Intel macOS wheels). Windows MSI and Linux AppImage are unsigned previews.
   - **Code signing caveats**: `Freefall-macOS.dmg` is ad-hoc signed and not notarized (first launch requires Privacy & Security **Open Anyway**). Source `make app` defaults to `FREEFALL_SIGNING=stable`, creating a self-signed certificate in `~/Library/Keychains/freefall-signing.keychain-db` with a mode-`600` password file at `~/Library/Application Support/Freefall/signing-keychain.pass` so macOS permissions survive rebuilds. Use `make app-adhoc` to avoid creating that keychain, or `make forget-signing` to delete it.
   - **Permissions target**: grant Screen Recording, Accessibility, Microphone, and (if prompted for Drive/Live) Input Monitoring to **Freefall.app** itself — granting them to Terminal, iTerm, Ghostty, Cursor, or VS Code does nothing for the app. Terminal-only `freefall run` uses the terminal's own grants.

4. **Enforce safety modes, privacy controls, and local configuration hygiene**:
   - **Modes & kill switch**: `Freefall.app` defaults to `Background` (acts in target app via Accessibility while your pointer stays put); `Dry-run` plans without posting; `Drive` takes over real mouse/keyboard (requires explicit Settings opt-in); `Guide` points and draws only. CLI `freefall run` stays dry-run unless `--live` is passed and confirmed. **Esc twice within 1 second** stops all actions and releases held keys. Confirmations always apply to logins, signatures, payments, quit, and close shortcuts.
   - **Screen, voice & password privacy**: the whole display streams to your chosen provider by default. Switch to **Private mode** (single target app), use local models (`ollama:`, `lmstudio:`, `vllm:`), and pair with on-device STT (`parakeet:v3`, `canary:180m-flash`, `whisper:small`, `whisper:turbo` — Python 3.12/3.13 for `local-stt`, HF revision + SHA-256 pinned) or loopback `whisper-local` (`http://127.0.0.1:8178/v1`, redirects and proxies refused). Password manager blackout does **not** cover browser extension popups, web vaults, Linux Wayland, or CLI `mss` fallback; Chromium AX password-field masking is documented as best-effort.
   - **Config & logs**: `CWD_CONFIG_UNTRUSTED` prevents a cloned repository's `./freefall.toml` from overriding providers, endpoints, keys, safety checks, `codex_bin`, or log directories — place trusted settings in `~/.config/freefall/config.toml`. API keys stay in the login Keychain (app) or env vars (CLI/self-started brain), never on disk. `runs/*.jsonl` logs are created `0o600` with typed values scrubbed (`[typed N chars: kind]`), though raw user request text remains logged.
   - **`chatgpt:` provider**: invokes the user's already-installed, signed-in local `codex` CLI in locked-down read-only ephemeral mode (shell, apps, plugins, browser, web search, and MCP servers disabled) without reading Codex credentials.

5. **Secure local MCP server integration**:
   - Prefer stdio (`freefall mcp`). For HTTP, bind strictly to loopback (`freefall mcp --http 127.0.0.1:8766`) and set `FREEFALL_MCP_TOKEN` to a random secret of at least 32 printable ASCII characters with no spaces (checked via `hmac.compare_digest`). Non-loopback HTTP hosts are refused by upstream code.
   - Exposed tools: `freefall_observe`, `freefall_run_task`, `freefall_task_status`, `freefall_tasks`, `freefall_act` (capped at 12 lines), `freefall_point`, `freefall_decide`, `freefall_stop`, and `freefall_set_mode`. Without the app connected, MCP runs in dry-run mode only.

6. **Gate all mutating actions with explicit user confirmation**:
   - Obtain confirmation before downloading release installers, running `make app` / `make brain-only` / `pip install`, modifying macOS Privacy & Security permissions, creating the local signing keychain, downloading ONNX STT models (`freefall speech-model install`), enabling `--live` or `Drive` mode, registering MCP servers, or running billable `freefall doctor --ping`.

## Examples

- **Verify a local `walidboulanouar/freefall` checkout against pinned SHA-256 digests**:
  ```bash
  python3 scripts/preflight.py --repo /private/tmp/freefall/checkout --json
  ```
- **Verify a downloaded macOS DMG against release checksums and build provenance**:
  ```bash
  shasum -a 256 -c --ignore-missing SHA256SUMS
  gh attestation verify Freefall-macOS.dmg --repo walidboulanouar/freefall
  ```
- **Build from the pinned commit without creating a local signing keychain**:
  ```bash
  git checkout 855d3eeb535fd69f07bb223c2dac695e5e71addf
  make app-adhoc
  ```
- **Run offline demo and readiness checks (no API key, no real input)**:
  ```bash
  make demo
  make doctor
  cat ~/Library/Application\ Support/Freefall/readiness.json
  ```
- **Register local stdio MCP in Claude Code**:
  ```bash
  claude mcp add freefall -- freefall mcp
  ```

## Best practices

- Start with `make demo` or `freefall run --provider fake:demo --decider local --text "show me a dry run"` before connecting paid model keys or enabling `--live`.
- Pin `FREEFALL_MCP_TOKEN` via `openssl rand -hex 32` when using HTTP MCP and never share the token with untrusted clients, since callers can observe screenshots and invoke gated actions.
- Keep Private mode enabled when working near sensitive apps, and do not rely solely on password manager blackout for browser extensions or Linux Wayland sessions.
- Treat `freefall.toml` inside third-party repositories as untrusted; inspect `~/.config/freefall/config.toml` and `make doctor` before running live tasks.
- Note that `freefall doctor --ping` sends billable text requests to providers with keys configured; prefer `freefall doctor` without `--ping` for offline checks.

## References

- [references/upstream.md](references/upstream.md) — pinned commit and release divergence notes, Python/Swift/Rust architecture, CLI/MCP/provider/STT reference, security and privacy boundaries, 1,155-file audit summary, and sibling comparison matrix.
- [references/source.json](references/source.json) — verified SHA-256 digests and GitHub blob URLs for 12 audited upstream files.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — authored routing, verified-install/look-alike, privacy/STT/safety-gate, and MCP/preflight eval scenarios.
