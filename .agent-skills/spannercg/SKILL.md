---
name: spannercg
description: >
  Operate cloudspannerecosystem/spannercg (@google-cloud/spannercg v0.1.19, MIT), Google Cloud's
  shared enterprise code graph served from Cloud Spanner Enterprise Property Graph (or local
  Spanner Omni Docker) over CLI, MCP (spannercg_explore, spannercg_list_repos), and agent
  plugins. Use when connecting engineers (spannercg connect, plugin setup, using-spannercg.md),
  onboarding/syncing multi-repo graphs with SCIP (spannercg setup, census, index, sync,
  drop-repo, repo-management.md), or deploying Spanner/IAM/WIF/Cloud Run sync with Terraform.
  Differentiate from local single-repo graph/search skills graphify, codebase-memory-mcp,
  codeflow, jeox, zvec-grep, serena, and AWS codekb. Triggers on: spannercg, spanner code graph,
  @google-cloud/spannercg, spannercg_explore, spanner omni code graph, cloudspannerecosystem/spannercg.
allowed-tools: Read Glob Grep Bash
compatibility: Offline preflight runs in Python 3.10+. Upstream @google-cloud/spannercg requires Node.js >=22.16.0 (or >=24.0.0; floor 22.13.0), gcloud ADC + Cloud Spanner Enterprise IAM (or local linux/amd64 Docker Spanner Omni), and optional Terraform >=1.5 with hashicorp/google >=6.4.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/cloudspannerecosystem/spannercg
  upstream_commit: e647ecc3732369f3ac5bdcbfcb592a780374b997
  pinned_at: "2026-12-24"
---

# SpannerCG (`cloudspannerecosystem/spannercg`)

Source-pinned operator guide for `cloudspannerecosystem/spannercg` (`@google-cloud/spannercg` v`0.1.19`, `MIT`), pinned at `e647ecc3732369f3ac5bdcbfcb592a780374b997` (`2026-12-22T22:48:43Z`). Zero upstream source code, plugins, grammars, or Terraform modules are vendored into `jeo-skills`.

## When to use this skill

- **Engineer read-only workflows (`using-spannercg.md`)**: connect a developer machine to a team's shared Cloud Spanner instance (`spannercg connect`, official agent plugin), inspect indexed repos (`spannercg repos`), and query verbatim line-numbered source, call paths, and blast radius across cloned and uncloned repositories via `spannercg_explore` / `spannercg_list_repos` MCP tools or CLI (`explore`, `status`, `query`, `node`, `callers`, `callees`, `impact`, `files`, `affected`).
- **Platform team workflows (`repo-management.md`)**: provision a shared Cloud Spanner Enterprise instance (`spannercg setup` or `terraform/`), scope corpora (`spannercg census`), publish compiler-verified SCIP graphs (`spannercg index --scip`), run stateless incremental CI sync (`spannercg sync --no-local-state`), inspect the local dashboard (`spannercg status --dashboard` on `127.0.0.1:7317`), or retire repos (`spannercg drop-repo`).
- **Local single-machine experimentation (Spanner Omni)**: test SpannerCG without a GCP project or ADC credentials via the local `linux/amd64` Spanner Omni Docker container (`spannercg setup --backend omni`, loopback `127.0.0.1:15000`).
- **Sibling & Overlap Disambiguation**:
  - `graphify`: local single-repo/corpus GraphRAG knowledge graph and persistent `.graphify/` context (no Cloud Spanner).
  - `codebase-memory-mcp`: local single-machine C/Go code-graph MCP server (local storage, no team-shared Spanner).
  - `codeflow`: local CLI dependency-graph visualization, blast-radius, health-score, and security scanner.
  - `jeox` (`scripts/jeox.py` / companion `jeo-code` repo `jeo jeox` — workspace code graph DB `.jeo/db/jeo.db`, not a catalog skill): repo-local SQLite call/symbol DB managed by `jeo-code`.
  - `zvec-grep`: local hybrid semantic/BM25/ripgrep workspace search without compiler SCIP call graphs.
  - `serena`: local SolidLSP language-server symbol navigation and surgical code editing.
  - `codekb`: AWS Labs enterprise cross-repository platform over Streamable HTTP MCP (`/mcp/mcp`) on AWS/ECS (vs Google Cloud Spanner Property Graph).

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/nonsymlink/path/to/spannercg` to verify all 12 pinned upstream SHA-256 digests in `references/source.json` (`runtime_verified=false`).

2. **Separate Engineer (Reader) vs Platform Team (Writer/Admin) roles and backend**:
   - **Engineers (Cloud Spanner reader)**: install the pinned CLI (`npm i -g @google-cloud/spannercg@0.1.19`) or an official host plugin (`agy plugin install https://github.com/cloudspannerecosystem/spannercg/plugin`, `claude plugin marketplace add cloudspannerecosystem/spannercg && claude plugin install spannercg@spannercg`, or `codex plugin marketplace add cloudspannerecosystem/spannercg && codex plugin add spannercg@spannercg`). Run `spannercg uninstall` before installing a plugin to prevent duplicate MCP servers. Authenticate with `gcloud auth login` and `gcloud auth application-default login`, then run `spannercg connect` (or pinned `npx --yes @google-cloud/spannercg@0.1.19 connect`). Engineers never index repos.
   - **Platform team (Cloud Spanner writer/admin)**: provision the shared Enterprise instance once via `spannercg setup` or `terraform/` (standalone template or reusable module `terraform/modules/spannercg?ref=v0.1.19`). Per repo, run `spannercg census`, publish `spannercg index --scip <artifact>`, commit `spannercg.json` (`repoId` and exclude patterns only), and automate `spannercg sync --no-local-state --scip <artifact>` from CI.
   - **Local Spanner Omni dev**: run the pinned `us-docker.pkg.dev/spanner-omni/images/spanner-omni:2026.r4-lts.1` image (`linux/amd64`, `--network host`, `--cpus=4`, `-v spannercg-omni:/spanner`, loopback `127.0.0.1:15000`), then run `spannercg setup --backend omni` and `spannercg index --store-source`. On Omni, `drop-repo` retains a verified-empty shell for immediate re-indexing.

3. **Enforce Cloud Spanner, IAM, Terraform, and billing boundaries**:
   - **Edition & Billing**: Spanner Property Graph requires **`ENTERPRISE`** or **`ENTERPRISE_PLUS`**. Default `spannercg setup` and Terraform provision 1–3 autoscaling nodes in `regional-us-central1` (65% CPU / 95% storage targets) — obtain explicit GCP project and billing approval before `spannercg setup` or `terraform apply`.
   - **Least-Privilege IAM & Keyless CI**: grant engineers only `roles/spanner.databaseReader`; grant writers/CI `roles/spanner.databaseUser`; grant `roles/spanner.databaseAdmin` only when dynamically creating or dropping `cg-*` databases. Prefer Terraform Mode B (pre-created `repos = [...]` with `grant_ci_database_admin = false`). Keep Workload Identity Federation CEL `attribute_condition` non-empty and never mint static service-account keys.
   - **DDL & Upgrade Safety**: Terraform sets `ignore_changes = [ddl]` on Spanner databases (schema updates require `gcloud spanner databases ddl update`). Default `deletion_protection = true` protects `codegraph-registry` and the Cloud Run v2 sync job. Major CLI jumps (for example `0.1.6` to `0.1.19`) require full re-indexing rather than blind stateless `sync`.

4. **Respect configuration, privacy, and security guard rails**:
   - Never commit GCP project, instance, database names, or credentials into `spannercg.json`. Coordinates belong in `~/.config/spannercg/config.json` or Layer 1 env vars (`SPANNERCG_SPANNER_BACKEND`, `SPANNERCG_SPANNER_ENDPOINT`, `SPANNERCG_SPANNER_PROJECT`, `SPANNERCG_SPANNER_INSTANCE`); do **not** set removed `SPANNERCG_REGISTRY_{PROJECT,INSTANCE,ENDPOINT}` variables.
   - Respect the SCIP downgrade guard (`spannercg sync` exits 1 if dropping compiler-verified coverage unless `--no-scip-guard` is intentionally passed).
   - Note `--store-source` stores verbatim source code inside Spanner `file_contents` (default off unless enabled); `spannercg status --dashboard` binds loopback `127.0.0.1:7317`.
   - The optional Rust N-API `codegraph-kernel` (`scripts/build-kernel.sh`) is not required; runtime defaults to bundled `web-tree-sitter` WASM grammars.
   - Usage telemetry is disabled by default with no destination configured; set `SPANNERCG_NO_UPDATE_CHECK=1` or `DO_NOT_TRACK=1` to suppress background release checks. Never run unpinned pipe-to-shell installers or unpinned `npx -y @google-cloud/spannercg`.

5. **Gate all mutating actions with explicit user confirmation**:
   - Obtain confirmation before installing global packages or agent plugins, running `spannercg install`/`uninstall`, launching `gcloud auth`, running `spannercg setup`/`index`/`sync`/`drop-repo`, running `terraform apply`/`destroy`, or starting Docker containers.

## Examples

- **Verify a local `cloudspannerecosystem/spannercg` checkout against pinned SHA-256 digests**:
  ```bash
  python3 scripts/preflight.py --repo /abs/path/to/spannercg --json
  ```
- **Engineer non-interactive connection using pinned package version**:
  ```bash
  npx --yes @google-cloud/spannercg@0.1.19 connect \
    --project "<PROJECT_ID>" \
    --instance "<INSTANCE_ID>"
  ```
- **Validate the Terraform module offline with mocked provider tests (Terraform >= 1.7)**:
  ```bash
  cd terraform/modules/spannercg && terraform init -backend=false && terraform test
  ```
- **Stateless CI incremental sync with SCIP artifact (Layer 1 env vars, no `.spannercg/` state)**:
  ```bash
  SPANNERCG_SPANNER_BACKEND=cloud \
  SPANNERCG_SPANNER_PROJECT="<PROJECT_ID>" \
  SPANNERCG_SPANNER_INSTANCE="<INSTANCE_ID>" \
  SPANNERCG_REGISTRY_DATABASE="codegraph-registry" \
    spannercg sync --no-local-state --scip build/index.scip
  ```

## Best practices

- Skip SpannerCG when the current repository lacks `spannercg.json` and `.spannercg/` and the task is local to that checkout — route to `graphify`, `codebase-memory-mcp`, `codeflow`, `jeox`, `zvec-grep`, or `serena` instead.
- Check staleness warnings and indexed commits (`spannercg repos`) before trusting graph answers for recently edited files; uncommitted working-tree edits are not in the shared graph.
- Keep `spannercg.json` minimal (`repoId` and `exclude` patterns only) and generate fresh SCIP artifacts from the exact commit being synced.
- Treat `codegraph-kernel` as an optional performance optimization and avoid re-running legacy `curl`-to-shell self-upgrade paths.
- Preserve both copyright notices (`Google LLC` and `Colby Mchenry`) when redistributing MIT-licensed upstream material.

## References

- [references/upstream.md](references/upstream.md) — pinned commit metadata, architecture, upstream `.agents/`/`.claude-plugin/`/`plugin/` inventory, CLI/Terraform/IAM/billing boundaries, security audit notes, and sibling comparison matrix.
- [references/source.json](references/source.json) — verified SHA-256 digests and GitHub blob URLs for 12 audited upstream files.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — authored routing, role-separation, Terraform/IAM/billing, and Spanner Omni security eval scenarios.
