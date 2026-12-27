# PDD Kit Upstream Reference (`githubnext/pdd-kit`)

Original clean-room synthesis grounded strictly in commit `74543c6415e80b6c2c367ef8100eaeee650cc80d` (release `0.0.20`). No upstream code, prompts, templates, docs, or binaries are vendored in `jeo-skills`.

## Provenance & Licensing

- **Repository**: `https://github.com/githubnext/pdd-kit` (Microsoft Research & GitHub Next research prototype; non-archived).
- **Pinned commit**: `74543c6415e80b6c2c367ef8100eaeee650cc80d` (`2026-12-26T20:33:19Z`, branch `main`).
- **Latest stable release**: `0.0.20` (published `2026-12-26T21:26:42Z`, exact match to pinned commit). Note: `package.json` intentionally stays at `0.0.0` on `main`. Separate tool-set prerelease tag: `tools-2026.12.20` (`6f0c5da20ac9eaeaa48e01df71223b0bf02fa032`).
- **Core SPDX license**: `MIT` (`LICENSE.md`, Copyright GitHub, Inc.).
- **Third-party notices (`THIRD_PARTY_NOTICES.md`)**:
  - Adapted skills under `apps/skills/core/` retain their own licenses (`Apache-2.0`: `fstar-coder`, `fstarverifier`, `krmlextraction`, `proofdebugging`, `smtprofiling`, `specreview`, `pal-proving`, `lean-mwe`, `lean-proof`; `MIT`: `lean4`).
  - `packages/core/src/backends/fstar-kit/` includes Apache-2.0 F* lexer tables (`fstar-scan-rules.ts`, `fstar-unicode.ts`, `LICENSE-FStar.txt`).
  - Separately downloaded proof toolchains carry distinct terms: Verus (`MIT`), Lean/Mathlib (`Apache-2.0`), LemmaScript (`MIT`), F*/PAL/pal-csharp (`Apache-2.0`), Gobra (`MPL-2.0` plus Go stdlib BSD-3-Clause stubs), TLA+ (`MIT`), Apalache (`Apache-2.0`), Eclipse Temurin JRE 21 (`GPL-2.0 WITH Classpath-exception-2.0`), GNU libiconv (`LGPL-2.1-only` / `LGPL-2.1-or-later`), GMP (`LGPL-3.0-or-later OR GPL-2.0-or-later`), OCaml/opam (`LGPL-2.1` with linking exception), and .NET runtime/SDK (`MIT`).
- **Security disclosure**: `SECURITY.md` directs vulnerabilities privately to `opensource-security@github.com` (not public issues/PRs).

## Architecture & Agent Integrations

- **Local layout**:
  - `~/.pdd-kit/app` — installed PDD Kit runtime, core skills, integrations, and native `ast_grep` module.
  - `~/.local/bin/pdd-kit` (macOS/Linux) or `%LOCALAPPDATA%\pdd-kit\bin` (Windows) — CLI launcher.
  - `~/.pdd-kit/tools/` — shared pinned proof-tool downloads (native Lean uses Elan's toolchain directory).
  - `~/.pdd-kit/statusline/AGENT.json` — saved previous status line when status-line integration is approved.
- **24 core skills** live under `apps/skills/core/` (workflow skills `pdd-kit-manual`, `pdd-plan`, `pdd-prove`, `pdd-setup`, `pdd-ship`, `pdd-voice`, `create-plan-artifact`, `pl-research`, plus backend/proof skills `lean4`, `lean-mwe`, `lean-proof`, `verus`, `lemmascript-typescript`, `pulse-c`, `pulse-csharp`, `gobra`, `tla`, `fstar-coder`, `fstarverifier`, `krmlextraction`, `pal-proving`, `proofdebugging`, `smtprofiling`, `specreview`).
- **10 supported agent integrations**:
  - Native `ast_grep` extension/plugin: `atomic`, `pi`, `opencode`, `amp`.
  - Stdio `pdd-kit mcp` server for `ast_grep`: `claude`, `codex`, `copilot`, `droid`, `gemini`, `kiro`.
  - Setup never replaces a `pdd-kit` plugin/extension/power/server from another source.
  - Status-line progress integration requires user approval (`--status-line yes|no`); without a terminal or explicit flag, setup leaves it disabled.
  - Integrations configure the remote read-only `pldb` MCP server (`https://pldb.kirancodes.me/mcp`) for PL paper lookup.
- **Structural code search (`ast_grep`)**:
  - Rust native module (`packages/natives/`) covering 62 grammars (including Verus `.rs`, F*/Pulse `.fst`/`.fsti`, Dafny `.dfy`, Lean 4 `.lean`, TLA+ `.tla`, plus 56 mainstream grammars).
  - 50 matches per call with `skip` paging; obeys `.gitignore` and skips `node_modules` unless named explicitly.
  - Refuses URLs (`https://`, `file://`), refuses `.pdd-kit/`, respects MCP roots when supported, and never falls back silently to text search if the native module fails to load.

## Verified CLI Reference

### Top-level (`bin/pdd-kit.mjs`, `packages/core/src/cli.ts`)

| Command | Purpose / flags |
|---|---|
| `pdd-kit --version` (`-v`) | Print version (`0.0.20` release archive; `0.0.0` source checkout). |
| `pdd-kit help [<command>]` | Help for root CLI or `tool`, `mcp`, `update`. |
| `pdd-kit setup [--agents LIST] [--status-line yes\|no] [--dry-run]` | Configure supported agent CLIs (`atomic`, `pi`, `claude`, `codex`, `copilot`, `droid`, `gemini`, `kiro`, `opencode`, `amp`). |
| `pdd-kit update` | Update to latest stable release (never prereleases or downgrades); blocked by `PDD_KIT_OFFLINE=1` (updates/notices only; use `ATOMIC_OFFLINE=1` or `PI_OFFLINE=1` to block proof-tool downloads). |
| `pdd-kit uninstall [--dry-run] [--purge] [--yes\|-y]` | Remove installed integrations/app; `--purge` also removes setup record and marked `~/.pdd-kit/tools` / Verus build dirs (interactive confirmation `purge` unless `--yes`). |
| `pdd-kit mcp` | Stdio MCP server exposing `ast_grep` (no CLI arguments). |
| `pdd-kit tool <command\|backend> ...` | Dispatch core tool utilities and proof-backend commands. |

### `pdd-kit tool` core commands (`packages/core/src/backends/tool-cli.ts`)

- `pdd-kit tool backend <file>[::<symbol>]...` — pick backend for each unit and explain why (supports `--subject protocol` / `--subject state-machine`).
- `pdd-kit tool lean install` — install pinned native Lean toolchain (checks release checksums, reuses Elan if present).
- `pdd-kit tool plan check [--repo <dir>] <plan.md>...` — validate operation plan shape, Glossary coverage, and unit-test alignment.
- `pdd-kit tool env [--shell sh\|powershell]` — emit session `PATH`/`VERUS_Z3_PATH`/`PDD_KIT_LSC_HOME` lines (always exits `0`; refuses symlinked tools folders or repo-tracked tool folders).
- `pdd-kit tool progress`:
  - `record <plan> <step> [--try <n>] [--backend <backend>] [--note <text>]`
  - `record --setup <backend> <step>` / `record --quick <step> [--note <text>]`
  - `plans <key>...`
  - `show [--format json\|checklist\|graph\|mermaid]`
  - `watch`, `status-line <agent>`, `hook`, `ref`, `open <number>`
  - Plan steps: `plan.intent`, `plan.backend`, `plan.spec`, `plan.check`, `plan.review`, `plan.write`, `plan.intent-review`, `plan.ready`, `approved`, `prove.implement`, `prove.attack`, `prove.repair`, `proved`, `blocked`, `failed`, `ship.build`, `ship.ci`, `ship.done`.

### Registered Proof Backends (`packages/core/src/backends/registry.ts`)

Every registered backend (`verus`, `lemmascript`, `pulse-c`, `pulse-csharp`, `gobra`, `tla`) provides `install`, `mutate`, `differential`, `spec-quality`, `source`, `knowledge`, and `ready`. Every in-place backend also provides `trust` and `trust-gate` (supporting `--check`).

| Backend ID | Extra commands |
|---|---|
| `verus` | `scaffold --crate DIR`, `report`, `build` |
| `lemmascript` | `report FILE [--axioms]` |
| `pulse-c` | `survey`, `report`, `toolchain` |
| `pulse-csharp` | `report`, `il` |
| `gobra` | `check FILE.go`, `report FILE.go` |
| `tla` | `tlc SPEC_FILE`, `cfg`, `apalache` |

## Project Artifact Layout

| Artifact | Purpose |
|---|---|
| `plans/__plan__.md`, `plans/<key>.md` | Module index and per-entrypoint plan (`Status: draft` or `Status: ready to prove`, promises, diagrams, decisions). |
| `research/__research__.md`, `research/<key>.md` | Paired evidence, assumptions, and proof strategy mirroring `plans/`. |
| `.pdd-kit/backends.json` | Optional committed overrides mapping `"languages"` (fallback allowed) or `"units"` (strict choice, stops if refused) to backend IDs. |
| `.pdd-kit/state/progress.json` | Self-gitignored run progress state updated under lock by `pdd-kit tool progress`. |
| `.github/pdd-kit/trust-gate.mjs` | Committed trust-gate script emitted by `pdd-kit tool <backend> trust-gate`. |
| `<crate>/src/verus_specs.rs` | Verus shared specs/lemmas (`pdd_spot` tests in crate). |
| `*.test.ts` + Lake config | LemmaScript SPOTs and Lean output beside `package.json`. |
| `<library>/pal_specs.h`, `pal.h`, `<Module>/` | Pulse for C specs and optional rewritten Pulse module. |
| `<project>/PalSpecs.cs` | Pulse for C# specs (SPOTs in C# test project). |
| `<package>/gobra_specs.gobra`, `*_spots_test.go` | Gobra specs and proof tests (`*_refute_NAME.go` with `//go:build pdd_refute_NAME`). |
| `<owner>/<Module>.model/` | TLA+ model, spec, TLC configs, and `crosscheck/` trace replay. |

## Spec Quality Gate Bars (`packages/core/docs/spec-quality.md`)

- **Outcomes**: exit `0` (`PASS`), exit `1` (`FAIL`), exit `3` (`PENDING REVIEW` — only unreviewed equivalent-mutant claims remain).
- **Mutation bars**: `100%` of judged non-equivalent mutants killed; `>= 10` judged mutants for `spec` and `>= 20` for `model`/`code` (or all valid sites if fewer); `<= 50%` unviable; `<= 20%` equivalent (each confirmed by an independent reviewer from a different model family); `<= 10%` timeouts.
- **Differential bars** (TLA+ model or extracted Pulse C): `>= 1,000` generated inputs (or `>= 100` traces for TLA+ replay); edge cases `>=` intent suite `T` (and `>= 1`); `0` disagreements; recorded random seed; `>= 80%` line coverage (or explicit reason if no coverage tool exists).
- Mutation never modifies string literals outside specs; fixed-string-only code files trigger a non-waivable `"no site to mutate"` refusal on `code` runs and rely on `spec` runs plus hand-written adversarial mutants.

## Recent Breaking Changes & Platform Constraints

- **0.0.20 (2026-12-26)**:
  - TLA+ liveness checks with `CONSTRAINT` or `ACTION_CONSTRAINT` now report `UNCHECKED` instead of passing (safety under constraints still passes).
  - TLA+ models whose initial predicate yields zero explored states now report `UNCHECKED` (ASSUME-only modules still pass).
  - Verus `trust` compares impl identities across macros and prevents binary/library name collisions; rerun `pdd-kit tool verus trust-gate` to refresh CI gates.
- **0.0.19 (2026-12-26)**:
  - Verus `--expect trusted.txt` requires all `pdd_spot` tests verified and full-path trait/unsafe impl names; missing trust annotations require `// TRUSTED: <why>`.
  - LemmaScript allows `//@ extern` imports again while rejecting undefined symbols in contracts.
  - `proved` refuses receipts when any file read by a check is git-ignored.
- **Platform requirements**:
  - Node.js `^22.18.0 || >=24.3.0` and `npm`; system `curl` for pinned tool downloads.
  - Linux Verus and Gobra Z3 require `glibc 2.38+` (e.g., Ubuntu 24.04+ / Debian 13+); Go `1.24+` (64-bit) required for Gobra.
  - Linux `musl` (Alpine) runs PDD Kit, TLA+, and `lsc`, but has no Rust/Go/C/C#/Lean proof tool builds.
  - Under WSL, projects stored on Windows drives may be unable to retain PDD Kit proof receipts.
  - Rust crates depending on `vstd` via git commit cannot be published to crates.io.
