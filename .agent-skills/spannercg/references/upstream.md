# Upstream Provenance: `cloudspannerecosystem/spannercg`

## Pinned Snapshot

- **Repository**: <https://github.com/cloudspannerecosystem/spannercg>
- **npm Package**: `@google-cloud/spannercg` (`0.1.19`)
- **Default Branch**: `main`
- **Pinned Commit**: `e647ecc3732369f3ac5bdcbfcb592a780374b997` (`2026-12-22T22:48:43Z`, PR #30 `fix(scip): parse Rust impl method names after closing brackets`)
- **Pinned At**: `2026-12-24`
- **License**: `MIT` (`LICENSE`, 1,101 bytes — `Copyright (c) 2026 Google LLC` and `Copyright (c) 2026 Colby Mchenry`; derived from `colbymchenry/codegraph`).
- **Additional Terms**: Bundled tree-sitter WASM grammars (`src/extraction/wasm/`) and C grammars (`codegraph-kernel/third_party/grammars/`) carry permissive third-party licenses. Google Cloud Spanner usage is governed by Google Cloud Terms of Service; local Spanner Omni usage is subject to Spanner Omni edition and license terms.
- **Vendoring Policy**: Zero upstream source code, plugins, grammars, screenshots, or Terraform modules are vendored into `jeo-skills`.

## Architecture Summary

- **Runtime**: TypeScript CLI, MCP stdio server (`spannercg serve --mcp`), and per-project idle-expiring helper daemon (`spannercg daemon`). `package.json` declares `engines.node`: `^22.16.0 || >=24.0.0` (upstream `CHANGELOG.md` documents runtime floor `>=22.13.0` / `>=23.4.0` on 23.x with `--liftoff-only` re-exec support for Node 25/26+).
- **Extraction Engine**: 34 supported languages parsed via 29 bundled `web-tree-sitter` `.wasm` grammars (`src/extraction/wasm/tree-sitter-*.wasm`), plus an optional Rust N-API native extraction kernel (`codegraph-kernel/`, built via `scripts/build-kernel.sh` when Rust/Cargo is present). Compiler-verified cross-file references are overlaid via `--scip` (SCIP artifacts for TypeScript/JS, Python, Java, Kotlin, C#, Go, Rust, Ruby, C/C++).
- **Storage Backends**:
  - **Google Cloud Spanner (Enterprise / Enterprise Plus)**: GoogleSQL Property Graph (`src/db/schema.spanner.sql`), database-per-repo (`cg-<repo-slug>`), shared catalog database (`codegraph-registry` via `src/registry/schema.registry.sql`), edges interleaved in source nodes with `TOKENLIST` search indexes.
  - **Local Spanner Omni (Docker)**: single-machine dev/experimentation backend (`localhost:15000`, `linux/amd64`, `--network host`, `-v spannercg-omni:/spanner`, no `gcloud`/GCP project needed). Note: upstream removed legacy Cloud Spanner emulator (`:9010` / `SPANNER_EMULATOR_HOST`).
- **Telemetry & Update Checks**: Usage telemetry is disabled by default with no destination configured (`CHANGELOG.md`). Background GitHub release checks (`src/upgrade/update-check.ts`) honor `SPANNERCG_NO_UPDATE_CHECK=1` and `DO_NOT_TRACK=1`.

## Upstream `.agents/`, `.claude-plugin/`, and `plugin/` Inventory

Inspected read-only at `e647ecc3732369f3ac5bdcbfcb592a780374b997` (none vendored):

- `.agents/plugins/marketplace.json` — Codex marketplace descriptor pointing to `./plugin`.
- `.claude-plugin/marketplace.json` — Claude Code marketplace descriptor pointing to `./plugin`.
- `plugin/` — cross-host plugin bundle containing `plugin.json`, `.antigravity-plugin/plugin.json`, `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `.codex-plugin/.mcp.json`, `gemini-extension.json`, `mcp.json`, `mcp_config.json`, conditional guidance (`rules/AGENTS.md`, `SPANNERCG.md`), and two upstream internal skills:
  - `plugin/skills/spannercg/SKILL.md` (querying `spannercg_explore` / `spannercg_list_repos`)
  - `plugin/skills/spannercg-setup/SKILL.md` (one-time machine connection wizard for Cloud Spanner or local Spanner Omni)
- All `plugin/` MCP manifests invoke pinned `npx -y @google-cloud/spannercg@0.1.19 serve --mcp`.

## Command & Configuration Reference (`using-spannercg.md` & `repo-management.md`)

| Role | Command | Purpose |
|---|---|---|
| Engineer | `spannercg connect` | Verify ADC + reader access, write `~/.config/spannercg/config.json` (coordinates only). |
| Engineer | `spannercg install` / `uninstall` | Register or remove stdio MCP server across supported coding agents. |
| Engineer | `spannercg repos` | List indexed repositories (`--json` supported). |
| Engineer | `spannercg explore "<query>" [--repo NAME]` | Return verbatim source, call paths, and blast radius from terminal. |
| Engineer | `spannercg query\|node\|callers\|callees\|impact\|files\|affected` | Targeted graph queries (all accept `--repo NAME`). |
| Engineer | `spannercg daemon` | Inspect or stop idle helper processes. |
| Platform | `spannercg setup [--backend cloud\|omni]` | Provision/verify shared Enterprise instance or bootstrap local Omni registry. |
| Platform | `spannercg census [--yes]` | Classify files and write recommended exclude patterns to `spannercg.json`. |
| Platform | `spannercg index [--scip PATH] [--store-source] [--no-local-state]` | Build and publish repo graph; writes `repoId` to `spannercg.json`. |
| Platform | `spannercg sync [--scip PATH] [--no-local-state] [--no-scip-guard]` | Publish incremental delta (CI-friendly stateless mode). |
| Platform | `spannercg status [--repo NAME] [--dashboard] [--port N] [--html FILE]` | Text health report or local loopback dashboard (`127.0.0.1:7317`). |
| Platform | `spannercg drop-repo <repoId> [--yes]` | Delete graph DB and registry rows (on Omni, retains verified-empty shell). |
| Platform | `spannercg unlock` | Clear stale local lock after a crashed index run. |

- **Environment variables (Layer 1 — overrides `~/.config/spannercg/config.json` completely)**: `SPANNERCG_SPANNER_BACKEND`, `SPANNERCG_SPANNER_ENDPOINT`, `SPANNERCG_SPANNER_PROJECT`, `SPANNERCG_SPANNER_INSTANCE`.
- **Environment variables (Layer 2 — per-run selectors)**: `SPANNERCG_SPANNER_DATABASE`, `SPANNERCG_REGISTRY_DATABASE`, `SPANNERCG_REGISTRY_REPO_ID`.
- **Removed variables (fail closed)**: `SPANNERCG_REGISTRY_PROJECT`, `SPANNERCG_REGISTRY_INSTANCE`, `SPANNERCG_REGISTRY_ENDPOINT`.
- **MCP tool expansion**: default exposes `spannercg_explore` (plus `spannercg_list_repos`); extend via `SPANNERCG_MCP_TOOLS=explore,node,search,callers`.

## Cloud Spanner, Terraform, IAM & Billing Boundaries

- **Edition & Cost**: Spanner Property Graph requires `ENTERPRISE` or `ENTERPRISE_PLUS`. Default `spannercg setup` and `terraform/` create `spanner-code-knowledge` in `regional-us-central1` autoscaling `1–3` nodes (65% high-priority CPU / 95% storage). Always verify GCP project and billing approval before provisioning.
- **IAM Roles (additive `google_spanner_instance_iam_member`)**:
  - Readers (engineers): `roles/spanner.databaseReader`
  - Writers / CI: `roles/spanner.databaseUser`
  - DB creation/drop (Mode A dynamic onboarding): `roles/spanner.databaseAdmin`
- **Terraform Modes (`terraform/` and `terraform/modules/spannercg?ref=v0.1.19`)**:
  - **Mode A (dynamic CLI onboarding)**: `repos = []`, CLI creates/drops `cg-*` DBs.
  - **Mode B (strict IaC / least-privilege CI)**: pre-create `repos = [...]` with `grant_ci_database_admin = false` and `grant_writer_database_admin = false`; handle >30-char slug collisions via `repo_database_overrides`.
  - **Keyless CI / WIF**: never mints `google_service_account_key`; requires non-empty fail-closed CEL `attribute_condition` scoped to GitHub org/repos, GitLab namespace/projects, or custom OIDC subjects.
  - **Managed Sync Runner (optional)**: Cloud Run v2 Job (`sync_targets` fanned out in parallel) + dedicated least-privilege Cloud Scheduler invoker SA (`roles/run.invoker` only), Secret Manager Git token injection stripped before SCIP/CLI execution, `execFileSync` argv arrays (zero shell interpolation).
  - **DDL & Lifecycle Safety**: `lifecycle { ignore_changes = [ddl] }` prevents destructive database replacement (apply schema changes via `gcloud spanner databases ddl update`). Default `deletion_protection = true` enforces API drop protection on `codegraph-registry`.
  - **Upgrade Warning**: Moving across incompatible CLI schemas (e.g., `0.1.6` to `0.1.19`) requires full re-index (`spannercg index` or replacing `cg-*` DB), not blind stateless `sync`.
  - **Mock Provider Tests**: `cd terraform/modules/spannercg && terraform init -backend=false && terraform test` (Terraform >= `1.7`).

## Security Audit Summary (`e647ecc`, 652 Files)

- **Verdict**: CLEAN — **0 genuine security blockers** across all 652 tarball files (720 git tree entries).
- **IOC / Control / Payload Checks**: `0` LeaderboardCoup/skills.sh IOCs (C2/relay domains, wildcard tunnel/static hosts, custom client headers, EtherHiding RPC/call indicators, and Windows host-file/binary indicators), `0` Unicode tag controls (`U+E0000..U+E007F`), `0` BiDi controls (`U+202A..U+202E`, `U+2066..U+2069`), `0` obfuscated loaders, `0` `eval()`, `0` keychain/browser-cookie exfiltration, `0` prompt injection, and `0` native OS binaries (`.exe`/`.dll`/`.so`/`.dylib`/`.pyd`/PE/ELF/Mach-O).
- **Binary Inventory (32 files)**: 3 PNG screenshots under `assets/*.png` and 29 tree-sitter parser `.wasm` files under `src/extraction/wasm/`.
- **Reviewed Benign Hits**:
  - `src/bin/codegraph.ts:95` and `src/installer/index.ts:54`: `new Function('specifier', 'return import(specifier)')` dynamic ESM import bridge inside CommonJS output.
  - `plugin/*.json`, `plugin/README.md`, `plugin/skills/spannercg-setup/SKILL.md`: pinned `npx -y @google-cloud/spannercg@0.1.19`.
  - `README.md:62` and `using-spannercg.md:61`: prose mentions of unpinned `npx -y @google-cloud/spannercg connect`; `BUNDLING.md:44` and `src/upgrade/index.ts:545` reference legacy `install.sh | sh` self-upgrade (no root `install.sh` exists at `e647ecc`). This operator skill enforces pinned `@google-cloud/spannercg@0.1.19` and forbids unpinned pipe-to-shell commands.
  - `.github/workflows/npm-publish.yml:114`: pinned `npx --yes google-artifactregistry-auth@3.5.0` inside upstream CI publish workflow.

## Overlap Disambiguation

| Tool / Skill | Scope & Backing Store | When to Prefer |
|---|---|---|
| `spannercg` | Shared multi-repo SCIP/tree-sitter graph on Cloud Spanner Enterprise (or local Spanner Omni) | Team-wide/uncloned repo queries, SCIP compiler-verified call flows, GCP/Terraform IaC |
| `codekb` | AWS Labs cross-repository platform over Streamable HTTP MCP (`/mcp/mcp`) | AWS/ECS-hosted enterprise cross-repo component discovery |
| `graphify` | Local single-repo/corpus GraphRAG knowledge graph (`.graphify/`) | Local persistent architectural corpus memory without Cloud Spanner |
| `codebase-memory-mcp` | Local single-machine C/Go code-graph MCP server | Fast local repo code graph without GCP infrastructure |
| `codeflow` | Local CLI dependency graph, blast radius, health score & security scanner | Local visualization, PR impact, and static health checks |
| `jeox` (`scripts/jeox.py` / companion `jeo-code` repo) | Workspace-local `.jeo/db/jeo.db` SQLite symbol/call DB (not a catalog skill) | Local Jeo workspace symbol callers/callees/impact |
| `zvec-grep` | Local hybrid semantic/BM25/ripgrep workspace search | Mixed docs/code semantic lookup without call graphs |
| `serena` | Local SolidLSP language-server MCP toolkit | Surgical symbol-level editing and LSP references |
