---
name: alma
description: >
  Operate yetone/alma (v0.4.3041, MIT with bundled third-party notices), the cross-platform AI agent harness and native Go+Mygo/mobile GUI client for herdr across macOS, Windows, Linux, browser WASM, iOS, and Android, paired with the alma-server Node/Go sidecar and E2E-encrypted alma-relay. Use when building or operating Alma desktop/web/mobile clients, alma-server (pnpm build:server, desktop-native, server-go), relay-server Cloudflare E2E tunnels, skill-first agent workflows, or postmortem and thread-ledger checks. Differentiate from herdr (terminal multiplexer daemon), orca (Git worktree coding-agent IDE), openbot (CopilotKit/AG-UI enterprise coworker platform), lokospace (Dual-Face plugin SDK), openmausbot (Electron bot-VM chat), and happy (Claude/Codex mobile relay). Triggers on: alma, yetone/alma, alma-server, alma-relay, herdr gui client, mygo alma.
allowed-tools: Read Glob Grep Bash
compatibility: Offline preflight runs in Python 3.10+. Upstream source builds require Go (1.27.3 in desktop-native/go.mod, 1.26.0 in server-go/go.mod), Node.js 22+, pnpm 10 (pnpm@10.14.0), plus Xcode/xcodegen for iOS or Gradle/Android SDK for Android.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/yetone/alma
  upstream_commit: ffd0e5582181b2c25b0d8188d705ff0a19fac1bd
  pinned_at: "2026-12-25"
---

# Alma (`yetone/alma`)

Source-pinned operator guide for `yetone/alma` (`v0.4.3041`, `MIT` with bundled third-party notices), pinned at `ffd0e5582181b2c25b0d8188d705ff0a19fac1bd` (`2026-12-25T00:28:02Z`). Zero upstream source code, native addons, or release binaries are vendored into `jeo-skills`.

## When to use this skill

- **Native desktop & WASM GUI client for `herdr` (`desktop-native/`)**: build, run, or package the Go + MyGo native client (macOS, Windows, Linux) or the browser Web UI compiled via `GOOS=js GOARCH=wasm` (`pnpm build:web`).
- **Headless sidecar & Go port (`electron/`, `server-go/`)**: operate or build `alma-server` (`pnpm build:server` producing `bin/server.mjs`, running on port `23001+`) with REST + WebSocket APIs, SQLite/Drizzle state, MCP, channels, and skill-first agent workflows (`server-go/` owns the port and delegates unported routes to Node).
- **Mobile & E2E relay (`ios-native/`, `android-native/`, `relay-server/`)**: build the SwiftUI iOS or Jetpack Compose Android client, or configure/verify the end-to-end encrypted `alma-relay` deployment on Cloudflare Workers/Durable Objects (`RELAY_TOKEN_SECRET`).
- **Repository governance & postmortem checks (`AGENTS.md`, `CLAUDE.md`, `postmortem/`, `shared/`)**: inspect thread-state ledger P0 reconciliation rules (`reconcileSnapshot`, `applyCacheMetadata`, `markLiveWrite`, `addTombstone`) and incident write-ups before touching chat/streaming code.
- **Sibling & Overlap Disambiguation**:
  - `herdr`: zero-Electron Rust terminal multiplexer daemon hosting parallel coding-agent panes over SSH/local sockets (Alma is the GUI/chat client for `herdr`).
  - `orca`: Git-worktree parallel coding-agent orchestration IDE and CLI (`orca worktree create`, orchestration dispatches, bots).
  - `openbot`: self-hostable CopilotKit/AG-UI/MCP enterprise coworker workspace across Docker Compose and Kubernetes Helm.
  - `lokospace`: MIT TypeScript seven-axis Dual-Face plugin SDK and `AppBlueprint v1` starter (separate closed-source desktop binary & hosted MCP).
  - `openmausbot`: Electron chat-room AI bot-team app where each sidebar contact owns a dedicated VM/computer.
  - `happy`: TweetNaCl E2E encrypted mobile/web remote control relay specifically for Claude Code and Codex CLI sessions.

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/nonsymlink/path/to/alma` to verify all 12 pinned upstream SHA-256 digests in `references/source.json` (`runtime_verified=false`).

2. **Follow the MyGo UI & skill-first architecture boundaries**:
   - All desktop and browser UI lives in `desktop-native/` (Go + vendored/patched MyGo in `third_party/mygo`, built to WASM with `pnpm build:web`). The legacy React renderer (`src/`, `web/`, `connected.html`) and Electron shell (`electron/main.ts`, `electron/preload.ts`, tray/IPC windows) are retired — do not extend them.
   - `electron/` is strictly the headless `alma-server` backend sidecar (`bin/server.mjs`), and `server-go/` is its incremental Go port.
   - Alma follows a skill-first design: self-contained skills invoke CLI commands via `Bash` rather than registering hardcoded built-in tools.
   - Before editing streaming/message state, read relevant `postmortem/` write-ups and enforce `shared/lib/threadStateLedger.ts` P0 rules (never replace live thread state via `setCurrentThread(<snapshot>)`; route fetches through `reconcileSnapshot` and cache patches through `applyCacheMetadata`).

3. **Enforce security, privacy, and supply-chain boundaries**:
   - **Browser-profile cookie importer (opt-in)**: `electron/tools/chromeProfileImporter.ts` and `desktop-native/internal/app/bp_scan.go` / `x3_safestorage.go` implement opt-in "Reuse a browser login" by reading Chromium `Cookies` SQLite databases and querying macOS Keychain (`security find-generic-password`) or Electron `safeStorage`. Never enable unattended browser-login import on shared/CI machines, and obtain explicit user approval before triggering Keychain prompts.
   - **Prebuilt native addon**: `native/macos-window/alma-macos-window.node` (139,296 B universal arm64+x86_64 N-API addon) is committed alongside its auditable source `native/macos-window/alma_macos_window.mm` and `build.sh`. Rebuild from source if your security policy forbids committed prebuilt binaries.
   - **`postinstall` hook & vendor downloads**: `package.json` runs `patch-package && node scripts/patch-ai-clone.mjs`, which patches a single `structuredClone(state.message)` call in `ai@7.0.30` (fails loudly if mismatched). `pnpm download-vendors` fetches `bun`, `uv`, `rtk` (`v1.3.0` Apache-2.0 `oss` edition, no BUSL), and `lark-cli` — review versions/hashes before running.
   - **Relay & telemetry defaults**: `relay-server/` uses E2E encryption plus HS256 `RELAY_TOKEN_SECRET` gating (`audience: alma-relay`, close code `4401` on invalid token). Keep `SENTRY_DSN`, `VITE_SENTRY_DSN`, `SENTRY_AUTH_TOKEN`, and `VITE_PUBLIC_POSTHOG_KEY` blank unless telemetry is explicitly approved. Never invoke unpinned `curl|sh` or `npx -y`.

4. **Honor root MIT and bundled third-party licenses**:
   - Root code is `MIT` (`Copyright (c) 2025-2026 yetone`), while `desktop-native/THIRD_PARTY_NOTICES.md` discloses bundled third-party assets carrying distinct terms: `@strudel/web` 1.3.0 (`AGPL-3.0-or-later`), `elkjs` 0.11.1 (`EPL-2.0`), Twemoji v17.0.3 (`CC-BY-4.0` graphics / `MIT` code), PDF.js (`Apache-2.0`), mammoth.js (`BSD-2-Clause`), Mermaid (`MIT`), and `goja` (`MIT`). Review copyleft obligations before redistributing modified binaries containing `@strudel/web` or `elkjs`.

5. **Gate all mutating actions with explicit user confirmation**:
   - Confirm with the user before cloning `yetone/alma`, running `pnpm install` (runs `postinstall`), executing `pnpm download-vendors`, building/signing desktop or mobile installers, deploying `relay-server` via `wrangler deploy`, importing browser cookies, or adding Sentry/PostHog credentials.

## Examples

- **Verify a local `yetone/alma` checkout against the 12 pinned SHA-256 digests**:
  ```bash
  python3 scripts/preflight.py --repo /abs/path/to/alma --json
  ```
- **Build `alma-server` and run the native MyGo desktop app (after user confirmation)**:
  ```bash
  pnpm install --ignore-scripts
  # Inspect scripts/patch-ai-clone.mjs, then run patch only if ai@7.0.30 matches:
  node scripts/patch-ai-clone.mjs
  pnpm build:server
  cd desktop-native && go run .
  ```
- **Run unit/type checks across Go and TypeScript layers**:
  ```bash
  cd desktop-native && go test ./...
  cd server-go && go test ./...
  pnpm exec vitest run && pnpm typecheck
  ```
- **Verify end-to-end encryption on the relay (zero plaintext leaks)**:
  ```bash
  node scripts/relay-e2e-crypto.mjs
  ```

## Best practices

- Use `herdr` directly when you only need a lightweight Rust terminal multiplexer without a desktop/mobile chat UI or `alma-server` sidecar.
- Inspect `scripts/patch-ai-clone.mjs` and `desktop-native/THIRD_PARTY_NOTICES.md` whenever upgrading `ai` or packaging redistributed builds.
- Keep `relay-server` behind `RELAY_TOKEN_SECRET` when hosting a shared relay, and validate `node scripts/relay-e2e-crypto.mjs` after any relay version bump.
- Report private security vulnerabilities through GitHub Security Advisories per `SECURITY.md` rather than public issues.
- Preserve copyright notices and third-party license disclosures (`desktop-native/THIRD_PARTY_NOTICES.md`) on any redistribution.

## References

- [references/upstream.md](references/upstream.md) — pinned commit metadata, monorepo layout, build/test matrix, 14,819-file static security audit summary, license notices, and sibling comparison matrix.
- [references/source.json](references/source.json) — verified SHA-256 digests and GitHub blob URLs for 12 audited upstream files.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — authored routing, architecture, security/privacy, and license verification eval scenarios.
