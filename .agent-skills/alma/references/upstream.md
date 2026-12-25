# Upstream Provenance: `yetone/alma`

- **Repository**: <https://github.com/yetone/alma>
- **Homepage / Docs**: <https://alma.now>
- **Pinned Commit**: `ffd0e5582181b2c25b0d8188d705ff0a19fac1bd` (`2026-12-25T00:28:02Z`, version `0.4.3041`)
- **Branch**: `main`
- **License**: `MIT` (`Copyright (c) 2025-2026 yetone`); bundled third-party licenses disclosed in `desktop-native/THIRD_PARTY_NOTICES.md`
- **Interface**: `hybrid` (native Go+Mygo desktop / browser WASM / iOS / Android GUI + headless `alma-server` + `alma-relay`)

## Repository Layout

| Path | Responsibility |
|---|---|
| `desktop-native/` | Native GPU desktop app in Go (`1.27.3`) + vendored/patched MyGo (`third_party/mygo`), plus WASM Web UI (`GOOS=js GOARCH=wasm`, `pnpm build:web`). |
| `electron/` | Headless Node.js `alma-server` sidecar (`bin/server.mjs` on port `23001+`): REST/WebSocket API, SQLite (Drizzle), AI SDK providers, MCP, relay, push. Legacy Electron shell is retired. |
| `server-go/` | Go (`1.26.0`) port of `alma-server`; owns the listening port and delegates unported features to the Node sidecar. |
| `ios-native/` | iOS / iPadOS app (Swift 6, SwiftUI; `xcodegen generate`). |
| `android-native/` | Android app (Kotlin, Jetpack Compose; `./gradlew :app:assembleDebug`). |
| `relay-server/` | Cloudflare Workers/Durable Objects deployment config for open-source `yetone/alma-relay` E2E tunnel (`LOCATION_HINT`, `FLOW_STREAM_WINDOW_KB`, `RELAY_TOKEN_SECRET`). |
| `shared/` | Cross-client contracts: locales, thread state ledger spec (`threadStateLedger.ts`), relay E2E, API types, themes. |
| `postmortem/` | Engineering incident write-ups; consult before modifying chat/streaming or agent lifecycle paths. |

## Build & Verification Commands (Upstream Reference)

- Requirements: Go (`1.27.3` for `desktop-native`, `1.26.0` for `server-go`), Node.js 22+, `pnpm@10.14.0`.
- Server + Desktop: `pnpm install && pnpm build:server && cd desktop-native && go run .`
- Tests: `cd desktop-native && go test ./...`, `cd server-go && go test ./...`, `pnpm exec vitest run`, `pnpm typecheck`.
- Relay E2E: `node scripts/relay-e2e.mjs`, `node scripts/relay-e2e-crypto.mjs`, `node scripts/relay-auth-e2e.mjs`.
- Note: `desktop-native/PACKAGING.md` documents packaging, signing, and vendor fetching (`-vendor fetch` downloads `bun`, `uv`, `rtk` v1.3.0 Apache-2.0 `oss`, and `lark-cli` with SHA-256 verification).

## Static Security Audit Summary (2026-12-25)

- **14,819 files audited** from the `116,358,850` B tarball at `ffd0e5582181b2c25b0d8188d705ff0a19fac1bd` (zero code executed).
- `0` LeaderboardCoup IOCs, `0` Unicode tag block (`U+E0000..U+E007F`), `0` `base64 -d | sh`, `0` unpinned `curl|sh`/`npx -y`, `0` `scripts/security-lint-skills.py` findings.
- `1` BiDi control match solely inside Go crash-regression test fixture `desktop-native/internal/app/art_file_diff_crash_test.go`.
- `1` committed native binary: `native/macos-window/alma-macos-window.node` (139,296 B, universal arm64+x86_64 N-API addon built via `build.sh` from audited `alma_macos_window.mm`). Not vendored into `jeo-skills`.
- `postinstall` (`scripts/patch-ai-clone.mjs`): idempotently removes a single `structuredClone(state.message)` allocation inside `ai@7.0.30`; fails loudly if pattern count differs from 1.
- Opt-in local browser-profile importer (`electron/tools/chromeProfileImporter.ts`, `desktop-native/internal/app/bp_scan.go`, `x3_safestorage.go`): accesses Chromium `Cookies` SQLite DBs and macOS Keychain Safe Storage only when the user invokes "Reuse a browser login". Gate behind explicit user confirmation.
- Telemetry env vars in `.env.example` (`SENTRY_DSN`, `VITE_SENTRY_DSN`, `SENTRY_AUTH_TOKEN`, `VITE_PUBLIC_POSTHOG_KEY`) default blank.

## Third-Party License Notes

Root `LICENSE` is `MIT` (`Copyright (c) 2025-2026 yetone`), while `desktop-native/THIRD_PARTY_NOTICES.md` discloses bundled assets including `@strudel/web` 1.3.0 (`AGPL-3.0-or-later`), `elkjs` 0.11.1 (`EPL-2.0`), Twemoji v17.0.3 (`CC-BY-4.0` graphics / `MIT` code), PDF.js (`Apache-2.0`), mammoth.js (`BSD-2-Clause`), Mermaid (`MIT`), and `goja` (`MIT`).

## Sibling Comparison Matrix

| Skill | Primary Role | Runtime / Stack |
|---|---|---|
| `alma` | Cross-platform chat GUI client for `herdr` + AI agent harness & E2E relay | Go + MyGo (desktop/WASM), Node/Go sidecar, SwiftUI, Compose |
| `herdr` | Terminal multiplexer daemon hosting coding-agent panes over local/SSH sockets | Zero-Electron single-binary Rust |
| `orca` | Git-worktree parallel coding-agent IDE, orchestration runs, bots, PR review | Desktop app + CLI |
| `openbot` | Self-hostable enterprise AI coworker workspace (AG-UI, MCP, Bot computers) | Bun/Docker Compose/Kubernetes Helm |
| `lokospace` | MIT Dual-Face plugin SDK & `AppBlueprint v1` starter (proprietary desktop/MCP separate) | TypeScript monorepo (`@lokospace/*`) |
| `openmausbot` | Local-first chat-room AI bot team with per-contact VMs | Electron + React 19 |
| `happy` | E2E encrypted mobile/web remote control for Claude Code & Codex CLI | Node CLI + TweetNaCl relay |
