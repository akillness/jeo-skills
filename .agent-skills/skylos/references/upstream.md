# Upstream Reference — `duriantaco/skylos` (`v5.14.0`)

All details below were verified directly against `duriantaco/skylos` at release tag `v5.14.0` (published `2026-12-29T14:17:26Z`), pinned commit `8cbb86e0b57f28d9bc816b64a18d501089c6f01c` (`2026-12-29T13:41:26Z`, `chore(main): release 5.14.0 (#1386)`). Zero upstream source files, binaries, or images are vendored into `jeo-skills`.

## 1. Source, License & Audit Summary

- **Repository**: `https://github.com/duriantaco/skylos`
- **Docs / Homepage**: `https://docs.skylos.dev` · `https://skylos.dev` · MCP docs `https://docs.skylos.dev/mcp-server`
- **License**: `Apache-2.0` (`LICENSE`, 10,754 bytes; `pyproject.toml` `license = "Apache-2.0"`)
- **Python requirement**: `>=3.11` (`pyproject.toml` `requires-python = ">=3.11"`)
- **Upstream security audit** (5,804 tracked files at pinned commit):
  - `0` LeaderboardCoup IOCs and `0` remote pipe-to-shell installers.
  - `1` BiDi Unicode control hit strictly inside test fixture `test/test_injection_stray_marks.py` (stray-mark detection regression test); `0` hidden Unicode controls in non-test code.
  - `1` tracked native binary upstream: `skylos/engines/go/skylos-go` (compiled Go analyzer engine).
- Selected 12 file SHA-256 digests and GitHub blob URLs are recorded in [source.json](source.json).

## 2. Installation & Optional Extras

| Channel / Extra | Command | Verified Dependencies / Notes |
|---|---|---|
| Core CLI | `pip install skylos` | Includes `libcst`, `tree-sitter` grammars (TS/Go/Java/PHP/Rust/C++/Ruby/Swift), `python-hcl2`, `networkx`, `pyyaml`, `ca9>=0.7.0`, `mcp>=1.0.0,<2`, `rich`, `textual`, `keyring`, `requests`. |
| LLM review | `pip install "skylos[llm]"` | Adds `litellm>=1.84.0,<1.107.0`, `aiohttp>=3.14.0`, `filelock>=4.2.1` for `--ai-review`, `--verify-security`, and `skylos agent scan|verify|audit|security-deep|remediate`. |
| Signed verdict | `pip install "skylos[verdict]"` | Adds `cryptography>=42` for `skylos verify-verdict`. |
| Dart parsing | `pip install "skylos[dart]"` | Adds `tree-sitter-dart-orchard>=0.3.2,<0.6` (ships no wheels; compiles C from source and requires a C compiler). |
| PostgreSQL `.sql` | `pip install "skylos[postgres]"` | Adds `pglast>=8.8,<9` for PostgreSQL checks (`--quality --danger`) and `cicd postgres-check`. |
| All extras | `pip install "skylos[all]"` | Installs all optional extras above plus `pytest>=9.0.2`. |
| Container | `docker run --rm -v "$PWD":/work -w /work ghcr.io/duriantaco/skylos:latest . -a` | Runs Skylos in Docker without installing Python packages locally. |

Additional runtime engines:
- **Go analyzer (`skylos-go`)**: included in Linux, macOS 12+, and Windows wheels; on other platforms `skylos doctor` prints the build command (`cd skylos/engines/go && go build -trimpath -o ... ./cmd/skylos-go`; `action.yml` uses Go `1.26.11`).
- **Container image scan (`skylos image scan`)**: requires an installed `trivy` binary on `PATH`.

## 3. Verified CLI Surface (8 Command Groups)

### Group 1 — Start Here & Daily Workflow
- `skylos setup [path] [--base REF] [--no-ci] [--no-codex]` — one-time repository setup (agent instructions, hooks/MCP, `[tool.skylos.done]`, PR workflow, code map).
- `skylos open [path] [--base REF]` — local browser UI bound to `127.0.0.1` only.
- `skylos doctor [--format text|json]` — install health, active configs, language engines (`--format json` skips credit balance lookup when a token exists).
- `skylos commands` · `skylos tour`.

### Group 2 — Code Scanning, Cleanup & Reports (Local, No Account/LLM Required)
- Main scanner: `skylos PATH [PATH ...]`
  - Check toggles: `-a` (all main checks: security, secrets, dependencies, quality, AI-code defects), `--danger`, `--secrets`, `--secrets-include-aws-key-ids`, `--quality`, `--ai-defects`, `--sca`, `--sca-threat-intel` (opt-in FIRST EPSS + CISA KEV via `ca9`, implies `--sca`).
  - Scoping & gating: `--confidence N` (default `60` in `action.yml`), `--diff [REF]`, `--baseline`, `--gate`, `--strict`, `--force` / `-f`, `--include-generated`, `--config-file PATH`.
  - Output: `--format rich|pretty|json|json-ci|llm|github|gitlab|concise|report-md|report-html`, `--json`, `--llm`, `--sarif`, `--tui`, `--tree`, `--output` / `-o`, `--progress auto|plain|off`, `--verbose` / `-v`.
  - Coverage, duplication & typing: `--coverage-report`, `--min-coverage`, `--min-new-coverage`, `--duplication`, `--max-duplication`, `--max-new-duplication`, `--code-health-base REF`, `--type-check`.
  - Dynamic / execution opt-ins: `--trace` (`--cache`, `--refresh-cache`, `--no-cache`), `--coverage` (does NOT execute project tests unless `--allow-coverage-execution` is also set), `--pytest-fixtures`, `--profile`, `--profile-output PATH`.
  - Optional AI / Cloud flags: `--ai-review`, `--verify-security`, `--model`, `--api-base`, `--upload`, `--no-upload`, `--verify` (Skylos Cloud neuro-symbolic prover), `--done-receipt PATH`, `--regression-replay PATH`.
- Subcommands: `lint`, `debt`, `report`, `suite`, `explain REPORT.json [--rule RULE] [--interactive]`, `graph` (`open|areas|relevant|show|find|impact|changes|describe|pending|import`), `secrets-history [PATH] [--ref REF --max-commits N]`, `sbom [path] [--format cyclonedx-json|spdx-json --license-lookup -o FILE]`, `review [path]`, `clean [path] [--dry-run|--apply]`, `cleanup [path] [--top N --from-report REPORT --no-state]`.

### Group 3 — Coding Agent Guardrails
- `skylos done [path] [--base REF | --session ID] [--map]` (plus `done map`, `done receipt`, `done replay`):
  - Without `--base`, compares uncommitted changes against `HEAD`, or commits against merge base of `origin/HEAD`/`origin/main`/`origin/master`/`main`/`master`; exits `2` with no receipt if there is nothing to compare.
  - Reads `[tool.skylos.done]` strictly from the base commit so a PR/agent branch cannot weaken its own checks.
  - Auto-runs `pytest`; non-pytest projects require `[tool.skylos.done] test_command = "..."`. Writes receipt to `.skylos/receipts/latest.json`.
  - Default check modes (`skylos/done/config.py`):
    - **Blocking (`block`)**: `tests_pass` (`SKY-A113`), `test_tampering` (`SKY-A110`, `SKY-A111`, `SKY-A112` — deleted/skipped/no-assertion/overwritten tests and loosened test/CI settings; `SKY-A101` weakened assertions stay advice), `gate_tampering` (`SKY-A114` — edits to `protected_paths`, `[tool.skylos]`, or CI Skylos workflow), `secrets` (`SKY-S101`), `test_special_casing` (`SKY-A115`, `SKY-A116`, `SKY-A117`), `security_controls`.
    - **Advisory (`advise`)**: `unknown_imports` (`SKY-D222`, `SKY-D225`, `SKY-D223`), `changed_lines_checked` (`SKY-A120`), `silenced_checks` (`SKY-A118`, `SKY-A119`, `SKY-A121`), `guardrail_tampering` (`SKY-A122`, `SKY-A125`), `branch_orphans` (`SKY-A135`, `SKY-A136`, `SKY-A137`).
    - **Off by default (`off`)**: `type_check`.
- `skylos verify [path]` (`--diff [REF]`, `--file`, `--range L1:L2`, `--project-context`, `--stdin`, `--no-security`, `--no-behavior`, `--no-dependency-hallucinations`, `--no-fail`, `--type-check`, `--format auto|json|human|short`):
  - Deterministic static AI-code check + `HIGH`/`CRITICAL` `SKY-D*` + `SKY-S*` + Python Git-HEAD behavior comparison (no LLM). `--diff` checks up to 200 changed files and skips behavior comparison.
  - Disambiguation: `skylos verify` = no-LLM static source verifier; `skylos agent verify` = LLM/Jev dead-code review; `skylos . --verify` = Skylos Cloud neuro-symbolic prover.
- Agent hooks & tools: `skylos agent install-hooks [--claude|--codex|--cursor]`, `skylos hook <session-start|pre-edit|post-edit|pre-read|pre-bash|post-bash|post-failure|stop|recheck>`, `skylos agent harden [--print|--write] [--offline]`, `skylos agent warm-cache [path]`, `skylos agent recap [PATH] [--days N]`, `skylos agent install-standards [--enforce RULE_ID]`, `skylos agent check-standards [path]`, `skylos agent pre-commit [path]`, `skylos stack {plan,verify}`, `skylos contract <init|validate|inspect>`, `skylos provenance [path]`, `skylos mcp [--transport stdio|sse|streamable-http]`.

### Group 4 — AI Review & AI App Safety
- No-LLM static app guardrails: `skylos discover [path]`, `skylos defend [directory] [--fail-on critical|high|medium|low --min-score N --owasp-framework llm|agentic --owasp-version 2024|2025 --owasp IDs --format table|json|md|sarif -o FILE]`, `skylos agent init [--path CONTRACT]`, `skylos agent test [CONTRACT] [--allow-remote]`.
  - `skylos defend` runs 13 deterministic checks: 10 weighted defense checks (`no-dangerous-sink`, `tool-scope`, `tool-schema-present`, `untrusted-input-to-prompt`, `prompt-delimiter`, `output-validation`, `rag-context-isolation`, `output-pii-filter`, `model-pinned`, `input-length-limit`) plus 3 non-gating ops checks (`logging-present`, `cost-controls`, `rate-limiting`), emitting a reproducible SHA-256 `attestation.digest`.
- Optional LLM review (`skylos[llm]`): `skylos key [list|add|remove]`, `skylos agent scan [path]`, `skylos agent verify <path>`, `skylos agent audit [path]`, `skylos agent security-deep [path]`, `skylos agent remediate [path]`, `skylos agent replay RUN_DIR`.

### Group 5 — CI/CD & Pull Request Gates
- CLI: `skylos cicd init [--ci github|gitlab|jenkins|bitbucket|azure|circleci|other --no-upload --risk-review --scan-path --analysis --no-baseline --python-version --default-branch]`, `skylos cicd gate [path]`, `skylos cicd review [path]`, `skylos cicd annotate [path]`, `skylos cicd risk-review [path] [--base REF]`, `skylos cicd postgres-check --base SHA --head SHA`, `skylos cicd pr-policy|pr-scan|pr-publish|agent-review`.
- Composite GitHub Action (`action.yml`): inputs `path`, `mode` (`scan` | `gate` | `review`), `diff` (`auto` | `false`), `analysis` (`dead-code security quality ai-defects secrets sca`), `confidence` (`60`), `postgres-policy`, `max-comments` (`15`), `upload-sarif`, `sarif-category`, `verify-security`, `verify-model`, `token`, `image` / `image-platform` / `image-fail-on` (Trivy container scan). Note: `--llm`, `--model`, `--defend`, `--risk-review`, `--claude-security`, `--advisory-gate`, `--done`/`--no-done`, `--triggers`, and `--force` in `cicd init` are GitHub Actions only.
- Pre-commit hooks (`.pre-commit-hooks.yaml`): `skylos-scan` (report-only `[".", "--json", "--confidence", "70", "--danger"]`) and `skylos-defend` (`["defend", ".", "--fail-on", "critical"]`).

### Group 6 — Release, Containers & External Scanners
- `skylos preflight [ARTIFACT]` (Linux ELF/CUDA vs `.skylos/gpu-targets.yml`)
- `skylos image scan IMAGE@sha256:<digest> --platform os/arch` (requires Trivy)
- `skylos verify-verdict BUNDLE [--commit SHA --require-passed --keys FILE]` (requires `skylos[verdict]`)
- `skylos ingest <trivy|claude-security>` (**Caveat**: `ingest claude-security` uploads to Skylos Cloud by default unless `--no-upload` is passed)
- `skylos compare [path] --against <report>`

### Group 7 — Config, Baselines & Utilities
- `skylos init`, `skylos baseline [path]`, `skylos whitelist [pattern|--show|--suggest [path]]`, `skylos rules <command>`, `skylos cache stats|clear [path]`, `skylos badge [--plain]`, `skylos sonar import [properties_file] [--quality-gate FILE --issues FILE --write-config]`, `skylos feedback [--github|--print]`.

### Group 8 — Skylos Cloud (Optional)
- `skylos cloud [PATH]`, `skylos login`, `skylos whoami`, `skylos project <status|list|use|create|unlink>`, `skylos sync <connect|pull|setup|upgrade>`, `skylos upload --retry` (`--list`), `skylos credits`.

## 4. Detection Categories & Rule IDs

- **Dead code (`SKY-U*`)**: e.g., `SKY-U001` unused function/method, `SKY-U003` unused variable (framework-aware for FastAPI, Django, Flask, pytest, Next.js, React, Laravel, Celery).
- **AI-code defects (`SKY-L*`, `SKY-D222`/`D223`/`D225`)**: e.g., `SKY-L012` missing local import target, hallucinated/typosquatted packages, invented package APIs, unfinished stubs, removed controls.
- **Security (`SKY-D*`)**: e.g., `SKY-D211` SQL injection, `SKY-D212` command injection, XSS, SSRF, path traversal, unsafe deserialization, ReDoS.
- **Secrets (`SKY-S*`)**: e.g., `SKY-S101` provider-shaped keys/tokens, structured AWS/Azure/GCP/JWK credentials, bounded Base64/percent/escape decoding (depth 2), local Git history (`secrets-history`).
- **Dependencies / SCA (`SKY-SCA-*`)**: known CVEs via OSV (`SKY-SCA-GHSA-*`), non-registry source changes (`SKY-SCA-SRC004`), npm publisher changes (`SKY-SCA-NPM-PUB001`), static reachability, license policy, CycloneDX 1.6 / SPDX 2.3 offline SBOM.
- **Coding-agent Done Gate (`SKY-A*`)**: `SKY-A101` weakened assertions (advice), `SKY-A110`–`A112` test tampering, `SKY-A113` failing/flaky/unfinished tests, `SKY-A114` gate tampering, `SKY-A115`–`A117` test special-casing, `SKY-A118`–`A121` silenced checks, `SKY-A122`/`A125` reviewer/scanner markers, `SKY-A135`–`A137` branch orphans.

## 5. Language Support Matrix & Depth Caveats

Verified from `README.md`, `docs/dead-code-language-plan.md`, `docs/ai-code-verification.md`, and `docs/done-gate.md`:

| Language | Dead code | Security | Quality |
|---|:---:|:---:|:---:|
| Python | Yes | Yes | Yes |
| TypeScript / JavaScript | Yes | Yes | Yes |
| Java | Yes | Yes | Yes |
| Go | Yes | Partial | Partial |
| PHP | Yes | Yes | No |
| Rust | Experimental | Partial | Partial |
| Ruby | Partial | Partial | No |
| Dart | Yes | Partial | No |
| C# | Partial | Partial | Partial |
| C++ | Partial | Partial | No |
| Kotlin | Partial | Partial | No |
| Swift | Partial | Partial | No |
| Shell | No | Partial | No |
| PostgreSQL | Unused CTE chains & unreachable CASE arms | Routine search paths, grants, login roles | Query filters, counts, index migrations, foreign keys |

Key caveats:
- **Python** has the deepest coverage; TypeScript/JavaScript and Java follow.
- **Rust** dead-code checks are experimental (`skylos . --confidence 40`); **C++** has only narrow file-local dead-code detection; **Shell** has no dead-code engine.
- **`skylos verify` local/workspace API proof** supports **Python, TypeScript/JavaScript, Go, and Java only** (for TS/JS, declared third-party and Node built-in imports are reported as `out_of_scope_references` rather than proved). PHP, Rust, Dart, C#, Kotlin, C++, and Shell emit unsupported checks and return `incomplete` (exit `2`).
- **`skylos done` test-tampering inventory** covers **Python and JS/TS** (full), **Go** (deletions are advice; losing all assertions or unconditional skip blocks), and **no inventory yet** for Rust, Java, Kotlin, C#, Ruby, PHP, Dart, Swift, Elixir, and C/C++ (prints `NOT RUN`, non-blocking on its own; relies on JUnit rerun on base when available).
- **Optional grammars**: `skylos[dart]` compiles C from source (no wheels); `skylos[postgres]` requires `pglast` and `--quality --danger`.

## 6. Configuration Keys & Precedence

- Discovery order per directory: `.skylos.toml` > `skylos.toml` > `pyproject.toml` (`[tool.skylos]` table). Subdirectory configs inherit from root unless `root = true`. Override path with `--config-file PATH` or `SKYLOS_CONFIG_FILE`.
- Core defaults (`skylos/config.py`): `complexity = 10`, `nesting = 3`, `max_args = 5`, `max_lines = 50`, `god_file_max_lines = 500`, `god_file_max_definitions = 40`, `god_file_max_top_level_definitions = 25`, `duplicate_strings = 3`, `check_circular = true`, `max_circular_deps = -1`, `nudges = true`, `security_enabled = false`, `secrets_enabled = false`, `quality_enabled = false`, `ai_defects_enabled = false`, `include_generated = false`, `strict_dependencies = false`, `license_deny = []`, `license_allow = []`, `license_exceptions = []`, `license_severity = "HIGH"`, `exclude = []`, `ignore = []`, `non_library_dirs = {}`.
- Key tables:
  - `[dead_code]` (`entrypoints`, `entrypoint_paths`, `entrypoint_modules`) — reachability roots so helpers stay live too.
  - `[overrides."<glob>"]` (`ignore`, `whitelist`, `reason`) — audited under `suppressed`.
  - `[whitelist]` / `[whitelist.documented]` / `[whitelist.temporary]` (supports `expires`).
  - `[masking]` (`names`, `decorators`, `bases`, `keep_docstring`).
  - `[gate]` (`fail_on_critical`, `max_security`, `max_high`, `max_quality`, `max_ai_defects`, `strict`).
  - `[done]` (`test_command`, `protected_paths`, `test_budget_seconds` default `300`, `checks.*` modes `block|advise|shadow|off`).
  - `[architecture]` (`strict`, `enforce_iad`, `check_package_cycles`, `layers`, `rules`).
  - `[test_coverage]`, `[duplication]`, `[supply_chain]` (`npm_registry_mirrors`, `internal_packages`), `[vibe]`.
- Inline suppression: `# skylos: ignore[SKY-XXXX] <reason>`.
- Policy precedence: `SKYLOS_POLICY_BASE` reads PR gate and `[tool.skylos.done]` from the trusted base commit; synced Skylos Cloud policy (`.skylos/config.yaml` / `SKYLOS_SYNCED_POLICY_FILE`) overrides repo-level `ignore`/`overrides` for mandatory checks.

## 7. Privacy, Network Egress & MCP Auth

- Local core scans (`skylos .`) have no analytics or heartbeat and never upload to Skylos Cloud unless `skylos cloud` or `--upload` is invoked (exception: `skylos ingest claude-security` uploads by default unless `--no-upload`).
- Notable network calls and opt-outs (`docs/privacy-and-network.md`):
  - Interactive terminal PyPI version lookup -> disable with `SKYLOS_NO_TELEMETRY=1`.
  - `--sca` / `-a` queries `api.osv.dev` (package names/versions only) and `ca9` may query `api.github.com` (sends `GITHUB_TOKEN` if set); `--sca-threat-intel` additionally queries `api.first.org` (EPSS) and `www.cisa.gov` (KEV) with CVE IDs only.
  - `--ai-defects` / `-a` / `verify` / `done` (`unknown_imports`) / package-install hooks query PyPI, npm, Go module proxy, and JSR -> disable with `skylos verify --no-dependency-hallucinations` or `unknown_imports = "off"`.
  - When a Skylos token (`SKYLOS_TOKEN`, `~/.skylos/credentials.json`, or CI OIDC) exists, scans fetch `GET /api/sync/rules` unless `SKYLOS_CUSTOM_RULES='[]'`; `skylos doctor` text mode fetches `/api/credits/balance` (use `--format json`).
  - Optional LLM flags/commands send bounded code/excerpts to the configured provider (`--api-base`/`--base-url` targets a local model); `TYPESAFE_API_KEY` sends dead-code candidates plus up to 64 KB source to `api.typesafe.ai` during `--ai-review` / Jev dead-code review.
  - **MCP Server (`skylos mcp`) Auth** (`skylos_mcp/auth.py`, `server.json`): `stdio` transport by default (`sse`/`streamable-http` require `SKYLOS_MCP_TOKEN` >=16 chars). Without `SKYLOS_API_KEY`, only `analyze` (5 calls/day) and the 8 local graph/change-map tools (`change_map`, `graph_find`, `graph_show`, `graph_impact`, `graph_areas`, `graph_relevant`, `graph_pending`, `graph_describe`) work; all other MCP tools require `SKYLOS_API_KEY` (validated against `SKYLOS_CLOUD_URL`). The local CLI needs no key.

## 8. Exit Codes

- **Main scan (`skylos PATH`)**: `0` scan finished (findings alone do not fail default scan); `1` findings with `--format concise` or `--strict`, or failed `--gate` (`--force` exits `0`); `2` usage error or incomplete analysis (refuses false clean result).
- **`skylos done` / `skylos verify` / `skylos cicd gate`**: `0` pass; `1` fail; `2` incomplete or could not run.
- **`skylos defend`**: `0` pass; `1` gate failed (`--fail-on`, `--min-score`, or policy `gate.*`).
