---
name: pdd-kit
description: >
  Operate githubnext/pdd-kit (0.0.20, MIT, research prototype) for Proof-Driven Development: formally verifying code in place across Lean (default), Rust/Verus, TypeScript/LemmaScript, C/Pulse, C#/Pulse, Go/Gobra, and TLA+ models via TLC/Apalache. Covers pdd-plan (with approval-gated pdd-setup, spec checks, and two-family review to Status: ready to prove), explicit prove approval, pdd-prove (mutate, differential, spec-quality, trust, two-family review), pdd-ship (trust-gate, CI), pdd-kit CLI, and ast_grep. Do not use for prose SDD without proofs (spec-kit), methodology-only ledgers (100x-engineer), Rattle/AnTT (rattle), math proofs (pequalnp-proofs), unit tests (tdd), or general orchestration (superpowers, ooo, aidlc-workflows, plannotator). Triggers on: pdd-kit, githubnext/pdd-kit, proof-driven development, pdd-plan, pdd-prove, pdd-ship, pdd-setup, verus trust-gate, lemmascript lsc, gobra, pulse-c, pulse-csharp.
allowed-tools: Read Glob Grep Bash
compatibility: Offline preflight runs in Python 3.10+. Upstream PDD Kit 0.0.20 requires macOS, Linux, or Windows (x64/arm64), Node.js ^22.18.0 || >=24.3.0 with npm, system curl for proof tool downloads, and a supported coding agent (Atomic, Pi, Claude Code, Codex, Copilot CLI, Droid, Gemini CLI, Kiro CLI, OpenCode, or Amp); Linux Verus/Gobra Z3 requires glibc 2.38+ and Go 1.24+ for Gobra.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/githubnext/pdd-kit
  upstream_commit: 74543c6415e80b6c2c367ef8100eaeee650cc80d
  upstream_release: "0.0.20"
  pinned_at: "2026-12-28"
---
# PDD Kit (`githubnext/pdd-kit`)

Clean-room operator guide for `githubnext/pdd-kit` release `0.0.20` (`MIT`, commit `74543c6415e80b6c2c367ef8100eaeee650cc80d`), a research prototype from Microsoft Research and GitHub Next that pairs coding agents with formal verification backends to plan, prove, gate, and ship verified software. No upstream source code, prompts, templates, documentation, or binaries are vendored here.

## When to use this skill

- Formally verifying an existing codebase, a new service, a migration, or a single pure function using `githubnext/pdd-kit`.
- Operating the PDD Kit lifecycle: `pdd-kit-manual`, `pdd-plan`, `pdd-setup`, `pdd-prove`, `pdd-ship`, and `create-plan-artifact`.
- Selecting, configuring, or running native Lean (Lake) or PDD Kit's 6 registered backends (`verus`, `lemmascript`, `pulse-c`, `pulse-csharp`, `gobra`, `tla`), `.pdd-kit/backends.json`, `pdd-kit tool` subcommands, `ast_grep`, or `.github/pdd-kit/trust-gate.mjs`.
- Handling explicit scoped requests cleanly:
  - **Plan only**: draft and check `plans/` and `research/` without modifying production code or installing proof tools.
  - **Explain only**: explain what a verifier can cover versus what stays tested or trusted, without installing tools or writing files.
  - **Tests only**: keep the request in unit/integration testing (`tdd` or `testing-strategies`) instead of claiming formal proof.
- Auditing project readiness offline with `scripts/preflight.py --json --project-dir <path>`.

## Boundaries & route-outs

| Request type | Route to |
|---|---|
| Prose/markdown Spec-Driven Development without formal proof backends (`specify` CLI, `/speckit.*`) | `spec-kit` |
| Methodology-only verification ledger workflow (`DeadInternetStudios/100x-engineer-skill`) | `100x-engineer` |
| Anthropic Rattle systems language, AnTT cubical prover, or x86-64/Linux model | `rattle` |
| Pure mathematics or complexity-theory Lean 4 proofs | `pequalnp-proofs` |
| Ambiguity-gated spec-first execution loop without formal verifiers | `ooo` |
| Example-based TDD, integration, or risk-based test suites | `tdd`, `testing-strategies` |
| General engineering workflows, subagents, worktrees, or approval gates | `superpowers`, `agentic-skills`, `aidlc-workflows` |
| Conversation-to-spec synthesis, vertical-slice ticketing, or visual plan/diff review | `to-spec`, `to-tickets`, `plannotator` |

Full boundary details live in [references/route-outs.md](references/route-outs.md).

## Verified installation & setup

Do **not** execute remote pipe-to-shell installers blindly. Use one of these verifiable paths after user confirmation:

1. **GitHub Release archive with checksum + build-provenance attestation** (`0.0.20`):
   ```bash
   gh release download 0.0.20 -R githubnext/pdd-kit \
     -p 'pdd-kit-0.0.20-PLATFORM.*' -p SHA256SUMS
   # macOS:
   shasum -a 256 --check --ignore-missing SHA256SUMS
   # Linux:
   sha256sum --check --ignore-missing SHA256SUMS
   # Verify signed provenance (GitHub CLI >= 2.52; replace .tar.gz with .zip on Windows).
   # Note: gh release download and bundle-less verification require GitHub sign-in.
   gh attestation verify pdd-kit-0.0.20-PLATFORM.tar.gz \
     --repo githubnext/pdd-kit \
     --cert-identity https://github.com/githubnext/pdd-kit/.github/workflows/release.yml@refs/tags/0.0.20
   ```
   Signed out: download the archive, `SHA256SUMS`, and `pdd-kit-0.0.20-provenance.sigstore.json` from the Releases page and append `--bundle pdd-kit-0.0.20-provenance.sigstore.json` to `gh attestation verify`.
2. **Pinned source checkout at `74543c6415e80b6c2c367ef8100eaeee650cc80d`**:
   - Clone `https://github.com/githubnext/pdd-kit` and check out `74543c6415e80b6c2c367ef8100eaeee650cc80d` (note: `package.json` stays `0.0.0` on `main`).
   - Inspect `./scripts/install.sh` and preview with `./scripts/install.sh --dry-run` before running it.
   - Installer flags include `--version TAG`, `--prerelease`, `--minimal`, `--agents LIST`, `--dry-run`, and `--verbose`.

After installing, verify and manage agent integrations explicitly:

- `pdd-kit --version` — confirm installed version (`pdd-kit 0.0.20` for release archives; `pdd-kit 0.0.0` from a checkout).
- `pdd-kit setup --dry-run` — inspect planned changes across detected agents and confirm `ast_grep` native module status.
- `pdd-kit setup --agents claude,codex --status-line yes|no` — supported agent IDs: `atomic`, `pi`, `claude`, `codex`, `copilot`, `droid`, `gemini`, `kiro`, `opencode`, `amp`.
- `pdd-kit update` — checks GitHub for a newer stable release (never prereleases or downgrades; blocked when `PDD_KIT_OFFLINE=1`).
- `pdd-kit uninstall --dry-run` — preview removal; `--purge` also removes marked toolchains in `~/.pdd-kit/tools` and Verus build folders; `--yes` skips interactive confirmation.

## End-to-end PDD workflow

1. **Route (`pdd-kit-manual`)**: Pick inline verification (one small pure function) or full planned flow (multi-file, stateful, async, concurrent, migration, or new project — defaulting to native **Lean** when no language is specified). For a new project or migration, present an architecture proposal before scaffolding.
2. **Plan & Set up (`pdd-plan` + `pdd-setup` + `create-plan-artifact`)**:
   - Settle intent and mirror the target's logical modules under `plans/` and `research/` with `plans/__plan__.md`, `research/__research__.md`, `plans/<key>.md`, and `research/<key>.md`. Start new plans with `Status: draft`.
   - **Gate 1 — Toolchain install approval**: Unless the user asked for **plan only** (in which case skip setup and do not install proof tools), obtain explicit user approval before running `pdd-setup` or installing toolchains. Discover pinned tool versions dynamically with `pdd-kit tool <backend> knowledge [<source file>]` (never hardcode tool versions from memory), run `pdd-kit tool lean install` for fresh native Lean projects, `pdd-kit tool verus scaffold --crate <dir>` for Rust crates, or `pdd-kit tool <backend> ready` to verify prerequisites, and load PDD Kit's pinned environment with `pdd-kit tool env [--shell sh|powershell]`.
   - Write formal contracts/models, SPOT tests, and plain-language behavioral walkthroughs, then check the spec with `pdd-kit tool plan check [--repo <dir>] <plan.md>`, `pdd-kit tool <backend> mutate --kind spec`, and `pdd-kit tool <backend> spec-quality --phase plan`.
   - **Plan review gate**: Advance to `Status: ready to prove` (`pdd-kit tool progress record <key> plan.ready`) only after `plan check` passes and **two independent reviewers on two different model families, neither the author's, pass the same round**.
3. **Gate 2 — Prove approval & Prove (`pdd-prove`)**:
   - Never start proving until the plan reports `Status: ready to prove` and the user explicitly asks to prove the plan. Record `approved` only on explicit confirmation.
   - Implement code and proofs in place. Never weaken specs to make a check pass; spec changes require re-review and re-approval.
   - For registered backends, run `mutate`, `differential`, and `spec-quality` (see bars in [references/upstream.md](references/upstream.md)), plus `trust` (in-place backends) or `tlc` (TLA+).
   - **Prove review gate**: A passing `trust` or `tlc` saves a receipt only — it never marks `proved`. Start each adversarial round with `pdd-kit tool progress record <key> prove.attack --try N` and record `proved` only after **two independent reviewers on two different model families, neither the author's, pass the same round**.
   - **Native Lean**: Native Lean is not in `registry.ts`; run `lake --wfail build`, keep the review rounds, and report the verdict in `research/<key>.md` — no `trust`, `mutate`, or `proved`.
4. **Ship (`pdd-ship`)**:
   - Wire the verified build artifact directly into release/package commands (no fallback to unverified copies) and add the CI steps emitted by `pdd-kit tool <backend> knowledge` before deploy/publish.
   - Run `pdd-kit tool <backend> trust-gate --check` for every in-place backend and lint changed CI files (e.g., `actionlint`).
   - Report every claim accurately using PDD Kit's three-tier taxonomy:
     - **Proven**: checked by the proof tool for all inputs covered by the approved spec.
     - **Tested**: checked by example/differential/trace tests, not mathematically proven.
     - **Trusted**: assumed without proof, with an explicit `// TRUSTED: <why>` rationale.

## Supported languages, backends & CLI

| Target | Backend ID | Proof strategy |
|---|---|---|
| Lean (default for new projects) | native Lean (`lean4` / Lake) | Directly in Lake package (`lake --wfail build`) |
| Rust | `verus` | In place (`src/verus_specs.rs`, `pdd_spot` tests) |
| TypeScript | `lemmascript` | In place (`//@` contracts translated to Lean via `lsc`) |
| C | `pulse-c` | In place via PAL (`pal_specs.h`), Pulse rewrite fallback |
| C# | `pulse-csharp` | In place via `palcs` (`PalSpecs.cs`) and `il` check |
| Go | `gobra` | In place for self-contained packages (`gobra_specs.gobra`) |
| Protocols / state machines | `tla` | TLC / Apalache model under `<Module>.model/` + trace replay |
| Unregistered languages (e.g., Python) | none | Trusted boundary backed by tests only |

Pin per-language or per-unit backend overrides in `.pdd-kit/backends.json`.

**Release `0.0.20` breaking change**: TLA+ liveness checks under `CONSTRAINT` or `ACTION_CONSTRAINT` and models whose initial predicate produces zero states now fail as `UNCHECKED` instead of passing vacuously. Verus `trust` compares impl identities across macros and binaries, and `0.0.19`+ rejects git-ignored proof/source dependencies from counting toward `proved`.

## Safety, privacy & approval guardrails

- **Research prototype**: Behavior and tool pins change rapidly across releases; review specs, assumptions, and release notes before relying on results.
- **Explicit approval gates**: Ask before downloading/installing proof toolchains (`~/.pdd-kit/tools`), editing agent settings (`pdd-kit setup`), starting proofs, running `git commit`/`push`, modifying CI, or deploying.
- **Network & privacy**:
  - Agent integrations add the remote read-only `pldb` MCP server (`https://pldb.kirancodes.me/mcp`) for PL paper search — do not send proprietary code or secrets in queries.
  - Set `PDD_KIT_OFFLINE=1` to block `pdd-kit update` network calls and update notices only (with `PDD_KIT_NO_UPDATE_CHECK=1` disabling passive checks); to block proof-tool downloads, set `ATOMIC_OFFLINE=1` or `PI_OFFLINE=1`.
  - Proof-tool downloads use system `curl` against pinned public archives with SHA-256 verification (no GitHub sign-in required; optional `GH_TOKEN`/`GITHUB_TOKEN` only for API rate limits).
- **Local-only `ast_grep`**: Refuses URLs (`https://`, `file://`) and refuses to search `.pdd-kit/`. When run via `pdd-kit mcp`, respects MCP roots and does not fall back to text search if the native module fails to load.
- **Soundness**: A proof covers only the approved rules. Never present a TLA+ model alone, a `Tested` claim, or a `Trusted` assumption as proven implementation code. Never expose secrets, `.env` values, or private tokens in `plans/`, `research/`, `// TRUSTED:` comments, or reports.

## Instructions

1. **Run offline preflight first** (read-only, zero network, zero secret reads, symlink-safe):
   ```bash
   python3 scripts/preflight.py --json --project-dir <path>
   ```
2. **Confirm scope & route**: Honor explicit limits (`plan only`, `explain only`, `tests only`). Route prose SDD, methodology-only ledgers, Rattle/AnTT, pure math Lean proofs, or general TDD/orchestration to the matching skill in [references/route-outs.md](references/route-outs.md).
3. **Check platform & tool posture**: Verify Node.js (`^22.18.0 || >=24.3.0`), `npm`, `curl`, glibc `2.38+` for Linux Verus/Gobra Z3, Go `1.24+` for Gobra, and musl Linux exclusions before proposing toolchain installs.
4. **Drive the two-gate PDD lifecycle**: plan intent → **approve toolchain install** → `pdd-setup` (skipped for plan-only requests) → spec checks (`pdd-kit tool plan check`, `mutate --kind spec`, `spec-quality --phase plan`) + two independent reviewers on two different model families (neither the author's) → `Status: ready to prove` → **explicit user request to prove** → `pdd-prove` (registered backends: `mutate`/`differential`/`spec-quality`/`trust`/`tlc` + two-family review rounds; native Lean: `lake --wfail build` + review rounds reported in `research/<key>.md`, no `trust`/`mutate`/`proved`) → `pdd-ship` (`trust-gate --check` + CI).
5. **Report honestly**: Distinguish `Proven`, `Tested`, and `Trusted` claims, cite exact commands/exit codes, note `0.0.20` `UNCHECKED` TLA+ semantics when relevant, and disclose all trusted boundaries and unchecked paths.

## Examples

- **Plan-only request**: "Plan formal verification for `src/billing/refund.rs` without installing tools or changing code." → Run `preflight.py --json --project-dir .`, verify `verus` candidate posture, draft `plans/billing/refund.md` and `research/billing/refund.md` in `Status: draft`, run `pdd-kit tool plan check` only if `pdd-kit` is installed, and stop before `pdd-setup`/`pdd-prove`.
- **Shipping gate check**: "Verify whether our repo's Rust crate and TLA+ model still pass PDD Kit 0.0.20 CI." → Check `.github/pdd-kit/trust-gate.mjs` and `tla` configs for `CONSTRAINT`/`ACTION_CONSTRAINT` liveness or zero-state models, report `pdd-kit tool verus trust-gate --check` and `pdd-kit tool tla tlc` prerequisites, and confirm no git-ignored files are read by proofs.
- **Route-out**: "Bootstrap `/speckit.specify` and `/speckit.tasks` for our web app." → Route to `spec-kit` rather than `pdd-kit`.

## Best practices

- Keep `plans/<key>.md` and `research/<key>.md` paired and mirroring logical project modules.
- Re-query `pdd-kit tool <backend> knowledge` instead of copying pinned verifier versions into docs.
- Treat `spec-quality` mutation/differential results (`100%` non-equivalent kill rate, `0` disagreements) as strong evidence complementing—not replacing—formal proofs.
- Commit `.github/pdd-kit/trust-gate.mjs` alongside verified code and run CI checks directly in workflows rather than behind drifting wrapper scripts.
- Keep `SKILL.md` operational steps aligned with the pinned upstream commit (`74543c6415e80b6c2c367ef8100eaeee650cc80d`) and report any upstream drift transparently.

## References

- Pinned upstream architecture, CLI, artifacts, and 0.0.20 notes: [references/upstream.md](references/upstream.md)
- Catalog-verified route-outs and boundaries: [references/route-outs.md](references/route-outs.md)
- Pinned provenance and SHA-256 digests (12 files): [references/source.json](references/source.json)
- Offline read-only preflight inspector: [scripts/preflight.py](scripts/preflight.py)
- Evaluation suite (authored, not executed): [evals/evals.json](evals/evals.json)
