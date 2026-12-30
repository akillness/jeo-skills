<div align="center">

<img src="assets/readme-cover.webp" alt="A red crayfish wizard and a hooded doll explore a glowing cosmic library of skills" width="100%">

# jeo-skills

**A library of agent skills and a guided setup for the coding agents you already use. Choose what to install, and keep optional integrations under your control.**

[![Skills](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fakillness%2Fjeo-skills%2Fmain%2F.agent-skills%2Fskills.json&query=%24.skill_count&label=skills&color=137E73&style=flat-square)](#-skills-list)
[![Categories](https://img.shields.io/badge/categories-10-12231E?style=flat-square)](#-categories)
[![Format](https://img.shields.io/badge/format-SKILL.md-AC6415?style=flat-square)](https://agentskills.io/specification)
[![CI](https://img.shields.io/github/actions/workflow/status/akillness/jeo-skills/ci.yml?branch=main&label=CI&style=flat-square)](https://github.com/akillness/jeo-skills/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-support-AC6415?style=flat-square&logo=buy-me-a-coffee)](https://www.buymeacoffee.com/akillness3q)

[Start](#-quick-start) · [How it works](#-how-it-works) · [Categories](#-categories) · [Install options](#-install-options) · [Runtimes](#-supported-runtimes) · [Router CLI](#-router-cli) · [Lifecycle](#-usage-tracking-and-cleanup) · [Integrations](#-optional-integrations) · [Catalog](#-skills-list)

**English** · [한국어](README.ko.md) · [Español](README.es-ES.md)

</div>

---

## License and attribution

Project-authored material is available under the [MIT License](LICENSE). When distributing copies or substantial portions, retain its copyright and permission notices. Third-party components may have different terms; see [upstream sources and licenses](docs/attribution.md) and their own license and notice files.

## ✨ At a glance

| Area | What you get |
|---|---|
| **Catalog** | One folder per skill: `.agent-skills/<name>/SKILL.md`, the open Agent Skills format |
| **Metadata** | Category, subcategory, interface, bundle and relationship data live once in `.agent-skills/skills.json` |
| **Router** | `jeo-skill` browses, searches and previews selections, then installs only what you pick |
| **Runtimes** | Shared and native install destinations, with explicit projections for GJC, Antigravity and Aside |
| **Lifecycle** | Local usage records identify skills with no observed loads; cleanup is previewed, reviewed and reversible |
| **Optional** | OpenSpace routing, Jev and Jevgrep have separate setup and approval boundaries; installing skills does not activate them |

## 🚀 Quick start

**Option A: let your agent install it.** Paste this into Claude Code, Codex, Antigravity CLI (`agy`), Kimi Code, Grok Build, OpenCode or another coding agent:

```text
Read https://raw.githubusercontent.com/akillness/jeo-skills/main/setup-all-skills-prompt.md in full and follow it to install the jeo-skills.
```

The guide detects your OS and agents. Its default full mode installs the catalog, seven pinned shared CLIs, and provisions the new `second-brain` vault (`~/vaults/jeo-second-brain`, opt-out via `JEO_SKILLS_SECOND_BRAIN=skip`) plus GitHub star (`JEO_SKILLS_STAR=true` default, `false` to skip) after confirming global/user scope; ask for "core only" or "minimal" to narrow it. Workspace activation, memory, context, database, provider and routing setup keep their opt-outs and host prerequisites, and existing vaults (such as `~/vaults/llm-wiki`) are never modified. See [the full setup guide](setup-all-skills-prompt.md) for exact boundaries.

**Option B: install the router, then pick skills.**

```bash
curl -fsSL https://raw.githubusercontent.com/akillness/jeo-skills/main/install.sh | bash
jeo-skill doctor                                    # check catalog and installer prerequisites
jeo-skill search "react performance"                # find skills
jeo-skill install react-best-practices --global --dry-run   # preview
jeo-skill install react-best-practices --global --yes      # install
```

> [!TIP]
> Add `$HOME/.local/bin` to `PATH` if `jeo-skill` is not found after installation. Selecting `context7` also provisions `ctx7@0.11.1` (Node.js 22.20+, non-Windows) and `install.sh` sets `JEO_SKILLS_STAR=true` by default — see [Install options](#-install-options) for boundaries and opt-outs.

## 🧭 How it works

<img src="assets/how-it-works.webp" alt="Five-step flow from the skill catalog through select, install and verify to the agent host, with optional OpenSpace routing, Jev control plane and Jevgrep, and a note that placing files does not activate a host or authorize a provider" width="100%">

<details>
<summary>Explore the path from catalog to host</summary>


1. **Catalog.** Skills stay flat as `.agent-skills/<name>/SKILL.md`. Taxonomy is metadata in `.agent-skills/skills.json`, not category folders.
2. **Router.** `jeo-skill` resolves names, bundles, categories and subcategories against `skills.json` and shows the exact selection before anything is written.
3. **Install.** Selections are delegated to `npx skills@1.7.0 add` and projected into each target runtime root using bounded-memory 256 KiB streaming copy+SHA-256 verification, iterative `os.scandir` traversal, and unchanged-file skip on re-runs.
4. **Load.** Each host discovers skills from its own root. Placement is not activation: loading, permissions, model choice and execution stay with the host.

</details>

## 🗂 Categories

<img src="assets/catalog-map.webp" alt="Ten skill categories as glowing tiles: Web, Infrastructure, Game, Creative Media, CLI Tools, AI and Agents, Engineering, Research and Analysis, Business, Utilities, each with its subcategories" width="100%">

| Category | Focus | Browse |
|---|---|---|
| 🌐 Web | frontend, backend, design, API, auth, data, testing, graphics | `jeo-skill list -c web` |
| 🏗 Infrastructure | deployment, environment, observability, security, cloud data | `jeo-skill list -c infrastructure` |
| 🎮 Game | client, web, design-ui, audio, motion-vfx, QA and release | `jeo-skill list -c game` |
| 🎬 Creative Media | image, video, motion, audio, presentation, diagram | `jeo-skill list -c creative-media` |
| ⌨️ CLI Tools | developer, AI, media, automation, search and benchmark CLIs | `jeo-skill list -c cli-tools` |
| 🤖 AI & Agents | orchestration, agent frameworks, evaluation, memory, planning | `jeo-skill list -c ai-agents` |
| 🧰 Engineering | code quality, testing, architecture, documentation, navigation | `jeo-skill list -c engineering` |
| 🔭 Research & Analysis | academic, web research, data analysis, experiments, intelligence | `jeo-skill list -c research` |
| 📣 Business | marketing, support, product discovery, strategy, execution, growth | `jeo-skill list -c business` |
| 🔧 Utilities | knowledge, files, git, workspace, project management | `jeo-skill list -c utilities` |

The full, generated list is in [Skills list](#-skills-list).

## 📦 Install options

| Goal | How |
|---|---|
| Everything, guided by your agent | Paste the setup prompt from [Quick start](#-quick-start) |
| Router only (default) | the one-liner as is |
| Router + `starter` bundle | one-liner with `JEO_SKILLS_SELECTION=bundle` |
| Full catalog, shared tools and workspace setup | one-liner with `JEO_SKILLS_SELECTION=all`; global/user scope is required for the shared tools, and project-only scope reports partial failure |
| Whole catalog without optional setup | `jeo-skill install --all --global --yes` (omit `--setup` and `--with-hooks`; includes Context7 CLI provisioning as described above) |
| Current project only | one-liner with `INSTALL_GLOBAL=false` |
| Preview without changes | one-liner with `JEO_SKILLS_DRY_RUN=true` |
| Specific skills | `jeo-skill install <name> [<name> ...] --global --yes` |
| Specific skills with setup/smoke | `jeo-skill install <name> ... --global --yes --setup` (add `--with-hooks` for supported hook steps only; see [setup guide](setup-all-skills-prompt.md#step-5--full-mode-shared-tools) for exact tool boundaries) |
| A bundle or category slice | `jeo-skill install --bundle <bundle> --global --yes` or `--category <id> [--subcategory <id>]` |
| Five program guides and one readiness report | `jeo-skill install --bundle github-five-programs --global --yes --setup`; the one-liner with `JEO_SKILLS_SELECTION=bundle JEO_SKILLS_BUNDLE=github-five-programs` prints the same report. Installation writes skill guidance; only the report is offline and read-only, and it does not install or run the upstream programs or ask for per-program approval |

Installer variables belong to `bash`, on the right side of the pipe:

```bash
URL=https://raw.githubusercontent.com/akillness/jeo-skills/main/install.sh
curl -fsSL "$URL" | JEO_SKILLS_SELECTION=bundle bash
curl -fsSL "$URL" | JEO_SKILLS_DRY_RUN=true INSTALL_GLOBAL=false bash
```

The shell dry run prints a bootstrap plan without installing files or tools; runtime support, account selection and catalog selections are validated during execution. After installing the router, use `jeo-skill install ... --dry-run` to resolve a catalog selection and preview its destinations. A preview does not verify host discovery or upstream readiness.

<details>
<summary><b>Bundles</b> — 18 curated starting sets</summary>
| Bundle | Skills |
|---|---|
| `starter` | jeo-skill, skill-standardization, codebase-search, git-workflow, debugging, testing-strategies, image-to-github-repo, obsidian-second-brain |
| `cli-core` | jeo-skill, rtk, semble, zvec-grep, graphify, scrapling, obsidian-second-brain |
| `web-frontend` | react-best-practices, responsive-design, web-accessibility, design-system, web-design |
| `web-backend` | api-design, authentication-setup, database-schema-design, backend-testing |
| `web-design` | web-design, design-system, responsive-design, web-accessibility |
| `infrastructure-core` | deployment-automation, environment-setup, monitoring-observability, security-best-practices |
| `game-client` | unity-gamedev-skill-pack, game-performance-profiler, awesome-gamedev-agent-skills, donchitos-game-studios |
| `game-web` | web-game-development, threejs-fundamentals, implement-fog-of-war |
| `game-art` | game-vfx, rfxgen, perfectpixel, open-design-game-ui-concept, unirig |
| `media-video` | video-production, video-shotcraft, video-motion-previs, shopping-shorts, filmcraft |
| `skill-authoring` | skill-standardization, write-a-skill, upskill |
| `product-management` | pm-skills, create-prd, user-stories, opportunity-solution-tree, north-star-metric |
| `langchain` | langchain-fundamentals, langgraph-fundamentals, deep-agents-core, langsmith |
| `knowledge-repositories` | 22 ontology, code-graph, memory and retrieval operators (`jeo-skill install --bundle knowledge-repositories --dry-run`) |
| `ui-design-repositories` | 10 source-pinned UI operators (`jeo-skill install --bundle ui-design-repositories --dry-run`) |
| `game-source-repositories` | 10 source-pinned game-dev tool operators (`jeo-skill install --bundle game-source-repositories --dry-run`) |
| `github-five-programs` | fabric, moneyprinter-v2, agent-s, google-maps-scraper, gitingest: five open-source program operators, four of them source-pinned (`jeo-skill install --bundle github-five-programs --dry-run`) |
| `coding-agent-ecosystem` | 19 curated coding-agent operators across context/memory, code intelligence/browser, methodologies, multi-agent orchestration, and telemetry (`rtk`, `thedotmack-mem`, `beads`, `context-mode`, `graphify`, `serena`, `context7`, `chrome-devtools-mcp`, `superpowers`, `spec-kit`, `gstack`, `official-agent-skills`, `ruflo`, `orca`, `wshobson-agents`, `happy`, `cc-switch`, `jarrodwatts-hud`, `ccusage`; excludes `oh-my-claudecode`) |

Most repository-operator skills are guides with pinned sources; installing them does not install, run or connect the upstream projects. Context7 CLI provisioning is the exception described below; activation and connections still need separate approval.

</details>

<details>
<summary><b>On-demand boundaries</b> — source-pinned operators, Context7 & GitHub star</summary>

| Skill / feature | Scope & boundary | Reference |
|---|---|---|
| `coding-agent-ecosystem` | 13 new source-pinned guides + 6 existing sibling operators from the 20-project coding-agent roundup (`oh-my-claudecode` excluded); catalog install copies docs & offline `preflight.py` only — plugin/MCP/daemon installs & live config switches need separate approval | [setup boundaries](setup-all-skills-prompt.md#coding-agent-ecosystem-on-demand-19-curated-repositories) · [licenses](docs/attribution.md) |
| `game-source-repositories` | 10 game-dev tool guides (physics, terrain, materials, VFX, nav, animation, meshes, noise); does not install or run upstream tools | [setup boundaries](setup-all-skills-prompt.md#game-development-source-guides-on-demand) · [licenses](docs/attribution.md) |
| [`rete`](.agent-skills/rete/SKILL.md) | Source-pinned operator for [`caviri/rete`](https://github.com/caviri/rete) `0.7.8` (single-file `.rete` RDF archives, SPARQL/SHACL, format `0x08`); `pip`/`npm` `rete-graph` excludes the native `rete` CLI, and `rete serve`, `--fetch-contexts`, S3/R2 CORS edits & hosted HF MCP calls on private graphs require explicit boundaries/approval | [setup guide](setup-all-skills-prompt.md#rete-single-file-rdf-archive--sparql-operator-on-demand) · [licenses](docs/attribution.md) |
| [`lightpanda`](.agent-skills/lightpanda/SKILL.md) | Guidance for Lightpanda 1.0.2 (fetch, CDP, MCP) + offline metadata doctor; browser install, site access, servers & credentials need separate approval | [setup guide](setup-all-skills-prompt.md#lightpanda-browser-operator-on-demand) |
| [`browser-use`](.agent-skills/browser-use/SKILL.md) | Guidance + offline preflight only; package/browser install, site access, cloud/model calls & accounts need separate approval | [setup guide](setup-all-skills-prompt.md#browser-use-operator-on-demand) |
| [`flide`](.agent-skills/flide/SKILL.md) | Decision-inference guide + offline preflight; model/package downloads, GPU use & server startup need separate approval | [setup guide](setup-all-skills-prompt.md#flide-decision-inference-on-demand) |
| [`impeccable`](.agent-skills/impeccable/SKILL.md) | Operator guide for `pbakaus/impeccable` 4.8.0 (shares `impeccable` folder name — run offline doctor first); npm, engine, hook, browser scans & live mode need separate approval | [setup guide](setup-all-skills-prompt.md#impeccable-design-operator-on-demand) |
| [`donchitos-game-studios`](.agent-skills/donchitos-game-studios/SKILL.md) | Pinned project-template operator (75 workflows + 3 aliases, offline 12-file check), not 78 global skills; cloning, `/adopt`, hooks & dependencies need separate approval | [research](.agent-skills/donchitos-game-studios/references/research.md) · [upstream](.agent-skills/donchitos-game-studios/references/upstream.md) · [setup](setup-all-skills-prompt.md#claude-code-game-studios-on-demand-project-template-not-global-skill-pack) |
| [`revfactory-harness`](.agent-skills/revfactory-harness/SKILL.md) | Source-pinned operator for [revfactory/harness v2.1.0](https://github.com/revfactory/harness/tree/92d9f1b29e7af81acebf51a9fcd1832e739a1414) (18-file hash preflight, `runtime_verified: false`); distinct from `harness2` & retired `harness` | [setup boundary](setup-all-skills-prompt.md#revfactory-harness-team-architecture-factory-on-demand) |
| [`elephant-goldfish-model`](.agent-skills/elephant-goldfish-model/SKILL.md) | Guides the [Google Elephant-Goldfish Model](https://github.com/google/elephant-goldfish-model) design/review flow; does not activate an upstream plugin, and fresh-context review requires isolated subagents | [setup boundary](setup-all-skills-prompt.md#elephant-goldfish-model-on-demand) |

**Context7 CLI (`ctx7@0.11.1`):** When a `jeo-skill install` selection includes `context7`, the router provisions `ctx7@0.11.1` via npm (Node.js 22.20+ required, unless `ctx7` already exists; unsupported on Windows and fails closed; `--dry-run` skips download). Project installs go under `.agents/context7`, global installs under `~/.local/share/jeo-skill/context7` (add its `node_modules/.bin` to `PATH`; incomplete occupied targets fail rather than overwriting). Direct `npx skills add` skips this; login, MCP registration, config writes and remote calls require separate approval.

**Default GitHub star (`JEO_SKILLS_STAR=true`):** `install.sh` stars `akillness/jeo-skills` by default via authenticated `gh` (PUT then GET readback; readback failures warn and continue). Set `JEO_SKILLS_STAR=false` to skip; `JEO_SKILLS_DRY_RUN=true` never writes to GitHub.

</details>

## 🖥 Supported runtimes

<details>
<summary>Find install roots and host-specific boundaries</summary>


| Runtime | Install target (`--agent`; router alias) | Global install destination | Project install destination |
|---|---|---|---|
| Jeo (`jeo-code`) | `jeo` (router alias → `universal`) | `~/.agents/skills` | `.agents/skills` |
| JeoPi | `jeopi` (router alias → `universal`) | `~/.agents/skills` | `.agents/skills` |
| Pi | `pi` | `~/.pi/agent/skills` | `.pi/skills` |
| OMP (`oh-my-pi`) | `omp` (router alias → `universal`) | `~/.agents/skills` | `.agents/skills` |
| GJC | `gjc` (router alias → `universal`; native projection follows) | `~/.gjc/agent/skills` (configuration overrides below) | `.gjc/skills` |
| Codex | `codex` | `~/.agents/skills` | `.agents/skills` |
| Claude Code | `claude-code` | `~/.claude/skills` (or `$CLAUDE_CONFIG_DIR/skills`) | `.claude/skills` |
| AGY (Antigravity CLI) | `agy` (`antigravity-cli` alias) | `~/.gemini/antigravity-cli/skills` | `.agents/skills` |
| Kimi CLI | `kimi` (registered target `kimi-code-cli`) | `~/.agents/skills` | `.agents/skills` |
| Grok Build | `grok` | `${GROK_HOME:-$HOME/.grok}/skills` | `.grok/skills` |
| OpenCode | `opencode` | `~/.agents/skills` | `.agents/skills` |
| Cursor | `cursor` | `~/.agents/skills` | `.agents/skills` |
| Crush | `crush` | `~/.config/crush/skills` | `.crush/skills` |
| Antigravity IDE | `antigravity` | `~/.gemini/config/skills` | `.agents/skills` (router destination; IDE discovery unverified) |
| Aside | `aside` + `--aside-account <id>` | `~/.aside/u/<id>/skills/user/` | — |

These are router install destinations, not proof that a host has discovered or loaded a skill. This guide uses **AGY** (`agy`) for the Antigravity CLI target; `antigravity-cli` is also accepted. Shared-root runtimes (Jeo, JeoPi, OMP, Codex, Kimi CLI, OpenCode and Cursor) use `~/.agents/skills` / `.agents/skills`; GJC, global Antigravity CLI/IDE and Aside receive explicit native projections after shared installation. GJC's global projection honors `GJC_CONFIG_DIR`, then `PI_CONFIG_DIR`, subject to the router's project `.env` trust and path guards, otherwise falling back to `~/.gjc/agent/skills`. Kimi Code also scans `${KIMI_CODE_HOME:-$HOME/.kimi-code}/skills`. The setup guide's Antigravity IDE procedure is global-only; a project destination alone does not establish IDE support.

Grok Build is the registry-native `grok` target and requires explicit setup selection: `JEO_SKILLS_AGENT=grok` for installation or `JEV_AGENT=grok` for a single Jev profile. The setup guide excludes it from host auto-selection by `PATH`, because a local `grok` binary may be the older Superagent/VibeKit CLI without an Agent Skill loader. Controller `detect` only reports binary inventory, not which implementation is installed. Confirm that separately; this guide does not replace or auto-upgrade that binary.

> [!NOTE]
> Installing writes skill files into a root. It does not sign in, start, or reload a runtime. Reload the host if a newly installed skill does not appear.

</details>

## 💻 Router CLI

<details>
<summary>Browse, install and inspect skills</summary>


| Command | What it does |
|---|---|
| `jeo-skill categories` | Categories and subcategory counts |
| `jeo-skill list -c <category> [-s <subcategory>]` | Skills in one slice |
| `jeo-skill search "<query>"` | Search names, descriptions and taxonomy |
| `jeo-skill related <name>` | Overlapping or sequential skills to consider together |
| `jeo-skill install ... --dry-run` | Preview a selection without writing files |
| `jeo-skill doctor` | Check the catalog, `npx`/Node.js prerequisites and the CLI link |
| `jeo-skill readiness [--global] [--json]` | Offline, read-only readiness report for fabric, moneyprinter-v2, agent-s, google-maps-scraper and gitingest |
| `jeo-skill usage scan` / `usage report` | Summarize observed skill-load and invocation events from supported local records |
| `jeo-skill prune-unused` / `restore` / `purge-quarantine` | Preview quarantine candidates, quarantine with `--apply`, restore or permanently purge quarantined copies |
| `jeo-skill prune-retired --global --dry-run` | Preview stale copies of retired catalog skills without removing them |
| `jeo-skill explore "<question>" --root <dir> --dry-run` | Preview optional Jevgrep document discovery over an existing source directory |

Set `JEO_SKILLS_CATALOG=/path/to/skills.json` to pin the catalog used by every command.

Recorded local dry-run example: this preview selected two skills and showed the destination and command. It did not install skills or validate a provider.

<img src="assets/jeo-skill-dry-run.svg" alt="Recorded dry-run selecting responsive-design and react-best-practices, showing the preview destination and proposed install command; no installation or provider validation" width="100%">

</details>

## 🧹 Usage tracking and cleanup

<img src="assets/skill-lifecycle.webp" alt="Skill lifecycle in three lanes: track (usage scan, local usage summary, used, protected, in grace, candidate), clean up locally (prune-unused preview, apply with Jev review, quarantine batch, restore or purge) and maintainer (retire-unused-skills.py, approved names, regenerate and validate, rollback on failure)" width="100%">

<details>
<summary>Review usage, quarantine and restore skills</summary>


`jeo-skill usage scan` reads supported local records (Claude, Codex, OpenCode, Gemini/Antigravity, Aside, jeo/jeopi/GJC/OMP/Pi sessions and the Jev injection ledger). It stores usage summaries and incremental scan metadata under `${XDG_STATE_HOME:-$HOME/.local/state}/jeo-skill`, not transcript bodies. It recognizes supported load, invocation and injection events rather than ordinary prompt mentions. Coverage depends on the host's retained records and supported event formats; it is not a complete history of every skill use.

| Status | Meaning |
|---|---|
| `used` | At least one recognized load, invocation or injection event was observed |
| `protected` | `jeo-skill`, the `starter`/`cli-core`/`infrastructure-core` bundles, `usage keep` pins and `usage relevance` protections |
| `in-grace` | No observed use yet, but within 30 days of tracking start or first install |
| `candidate` | No observed use after the grace period; eligible for quarantine |

```bash
jeo-skill usage scan
jeo-skill usage report --status candidate
jeo-skill prune-unused --global                                   # preview only
jeo-skill prune-unused --global --apply --skip-jev-review         # or --jev-profile <p> --allow-remote
jeo-skill restore --list
jeo-skill restore --batch <batch-id> --apply
jeo-skill purge-quarantine --older-than 30 --apply                # permanent
```

> [!IMPORTANT]
> Zero observed uses is not proof of lifetime non-use: runtimes may have deleted older history. `--apply` rescans first and refuses when a present record store cannot be read. Only copies that provably match this catalog are moved; third-party copies and symlinks are kept.

Removing a skill from the catalog itself is a separate maintainer step in a repository checkout. It previews by default; `--apply` needs comma-separated approved names plus a review choice, then regenerates the projections, validates and rolls back on failure:

```bash
jeo-skill usage report --json > report.json
python3 scripts/retire-unused-skills.py --usage-report report.json                     # preview
python3 scripts/retire-unused-skills.py --usage-report report.json --apply \
  --approve name-a,name-b --skip-jev-review          # or --jev-profile <p> --allow-remote
```

</details>

## 🔄 Keeping installed skills current

<details>
<summary>Refresh the shared root and reconcile symlinked hosts</summary>


For installations configured with per-skill host symlinks, refresh the **shared root only** (`~/.agents/skills`), then reconcile the host links. The [setup guide](setup-all-skills-prompt.md) also supports native copies, so not every full installation has this layout. Current per-host router installs reject symlink destinations rather than updating through them; do not replace linked host slots with copy installs.

```bash
bash scripts/skills-upgrade.sh              # pull → doctor → refresh → prune → reconcile → verify
bash scripts/skills-upgrade.sh --dry-run    # plan without writes
python3 scripts/refresh-host-links.py       # link plan only (read-only)
```

What each step does:

1. `git pull --ff-only` on the trusted checkout — any non-fast-forward stops the run
2. `jeo-skill doctor` reports catalog metadata, installer prerequisites and CLI-link status; it does not run the catalog-projection validators
3. `jeo-skill install --all --global --yes` rewrites the shared root with the latest catalog (and `scripts/skills-upgrade.sh` refreshes non-symlink `~/.agents/jev/skills.json` snapshots when present)
4. `jeo-skill prune-retired --global` removes retired catalog copies (the legacy-dedupe step)
5. `scripts/refresh-host-links.py --apply` creates links for newly added skills, removes dangling ones, and **never deletes host-local non-catalog skills**
6. verification: a broken-link scan of the helper's known host roots (skipped during dry run); the earlier doctor is informational and does not gate the upgrade

| Option | Effect |
|---|---|
| `--hosts <list>` | Override hosts (default `claude,pi,gjc,antigravity,cursor,aside-user,opencode-config`) |
| `--skip-pull` | Skip the checkout update; later install steps may still need network access |
| `--replace-copies` | Also convert stale real-dir copies into links (quarantined first) |
| `SKILLS_UPGRADE_HOSTS` | Default hosts via environment |

Replaced directory copies are quarantined under `~/.local/state/jeo-skill/quarantine/upgrade-<UTC>/`. Stale symlinks are unlinked, and incorrect managed symlinks are recreated in place; those links are not quarantined. Reconciliation leaves healthy host links unchanged; the shared-root refresh still invokes the skill installer on each run.

### Scheduled refresh

`scripts/com.jeo-skills.skills-upgrade.plist` is a launchd template that runs the upgrade weekly (Monday 09:30) with logs under `~/.local/state/jeo-skill/upgrade.log`. If `npx` is missing from `PATH`, the script looks for an available nvm Node bin. Install it with:

```bash
cp scripts/com.jeo-skills.skills-upgrade.plist ~/Library/LaunchAgents/
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.jeo-skills.skills-upgrade.plist
```

</details>

## 🔌 Optional integrations

<img src="assets/jev-control-plane-flow.webp" alt="Jev control-plane flow in four columns: (1) host hook entry for 15 hosts, split into native extensions, hooks/adapters and manual harness, then a fail-closed profile and TTL cache gate; (2) the route-skills pipeline (abstain, BM25 plus dense hybrid with RRF, verify gate, inject mode) and the turn protection loop (prune-context, review and gate-tool, moderate, evaluate-run); (3) semantic sidecars on ports 18018 and 18019 and a priority queue on 127.0.0.1:8017; (4) trust-tiered backends (api, systemone, local, ollama, lmstudio) behind a trust firewall. Three guardrails along the bottom: host permissions stay authoritative, fail closed with no silent fallbacks, and only attested heads can return permit" width="100%">

<details>
<summary>Choose an optional routing or discovery integration</summary>


| Integration | Purpose | Setup |
|---|---|---|
| **OpenSpace** | Optional local prompt-time skill finder and routing | [OpenSpace setup](setup-all-skills-prompt.md#openspace-skill-finder-and-prompt-time-skill-routing) |
| **Jev** | Decision harness: hybrid BM25+metadata skill routing (optional `bge-m3` + `bge-reranker-v2-m3` v3 backends, hierarchical `SKILL.toon`/section assist), context/memory pruning, action & tool gating, moderation, and run evaluation | `bash jev/jev-setup.sh --profile <name> ...` · [jev/README.md](jev/README.md) |
| **Jevgrep** | Remote discovery over selected skill or wiki documents | `jeo-skill explore "<question>" --root <dir> --dry-run` · [jevgrep](.agent-skills/jevgrep/SKILL.md) |

These integrations are independent of catalog installation and of each other. Jev and Jevgrep can send data to a configured backend. In `jeo-skill`, commands that call them (`prune-unused --apply`, `usage relevance`, `explore`) refuse remote use without `--allow-remote`; the standalone Jev harness sends to its configured backend directly, so approve a hosted profile before using it. OpenSpace setup and host activation also require their own approval.

### Jev profiles follow the current coding agent

After a separate backend opt-in, the [setup guide](setup-all-skills-prompt.md#jev-control-plane-harness-system-one) configures each detected host independently. After each successful host setup, it calls the existing controller in config-only mode to create or update the canonical `~/.agents/jev/agents.json` binding while preserving native/scope/custom assignments and mappings for other hosts; this does not register hooks. See the [detailed host map](jev/jev-control-plane.rule.md#activation-and-profiles) for the authoritative boundaries.

| Host | Default profile | Standalone setup destination | Jev boundary |
|---|---|---|---|
| `jeo` | `jeo` | `jeo` | adapter-only unless separately verified |
| `gjc` | `gjc` | `gjc` | adapter-only |
| `jeopi` | `jeopi` | `jeopi` | native session extension |
| `pi` | `pi` | `pi` | native session extension |
| `omp` | `omp` | `omp` | native session extension |
| `codex` | `codex` | `codex` | native hooks |
| `claude` | `claude` | `claude-code` | native lifecycle |
| `agy` | `agy` | `agy` | manual harness only; no Jev hooks |
| `kimi` | `kimi` | `kimi-code-cli` | manual harness only; no Jev hooks |
| `grok` | `grok` | `grok` | explicit-selection-only manual harness; no Jev hooks |
| `opencode` | `opencode` | `opencode` | adapter-only; no native hooks |
| `cursor` | `cursor` | `cursor` | hook runner installed by `hooks-install --agent cursor` (advisory skill names, optional review); not live-verified |
| `crush` | `crush` | `crush` | manual harness only; no Jev hooks |
| `antigravity` | `antigravity` | `antigravity` | manual harness only; no Jev hooks |
| `aside` | `aside-u<account>` | `aside` | adapter-only; account-specific, no native hooks |

Host selection is `JEV_AGENT` > `JEO_SKILLS_AGENT`; an absent selector or `universal` means all detected hosts. For one selected host, profile precedence is `JEO_SKILLS_JEV_PROFILE` > `JEV_PROFILE` > the existing canonical `agents.json[host].profile` mapping > the same host ID. Aside requires a selected account and uses `aside-u<account>` by default. A custom profile requires one selected host; setup preserves existing assignments and rejects invalid or shared mappings.

Standalone setup takes the skill-install destination as `--agent`; the controller takes the canonical host ID. The Jev harness itself has no `--agent` option or host autodetection. Profile configuration enables explicit harness use only unless the table above says a verified native boundary exists.

Inspect the selected profile with this safe read-only status command; it may probe configured local backends but does not run inference:

```sh
: "${JEV_PROFILE:?Select the current agent profile first}"
node ~/.agents/jev/jev-harness.mjs --profile "${JEV_PROFILE:?Select the current agent profile first}" status
```

</details>

## 📚 Skills List

> Generated from `.agent-skills/skills.json` · 648 skills · expand a category to see its skills.

### 🌐 Web (98)

Subcategories: `frontend` (19), `backend` (4), `design` (22), `api` (2), `auth` (1), `data` (16), `testing` (6), `accessibility` (1), `performance` (1), `graphics` (19), `capture` (7)

<details>
<summary>Show Web skills</summary>

| Skill |
|---|
| `ax` |
| `react-best-practices` |
| `react-bits` |
| `state-management` |
| `amrouter` |
| `colibri` |
| `pydantic-ai` |
| `astryx` |
| `build-daily-inspiration-sites` |
| `daily-ui-inspiration-capture` |
| `design-first-ui-prompting` |
| `design-system` |
| `devup-ui` |
| `html-to-interaction-prompts` |
| `lazyweb` |
| `responsive-design` |
| `stitch-skills` |
| `web-design` |
| `api-design` |
| `api-documentation` |
| `authentication-setup` |
| `database-schema-design` |
| `payloadcms` |
| `supabase-agent-skills` |
| `typesense` |
| `backend-testing` |
| `browser-harness` |
| `playwriter` |
| `web-accessibility` |
| `optimize-web-animations` |
| `threejs-animation` |
| `threejs-fundamentals` |
| `threejs-geometry` |
| `threejs-interaction` |
| `threejs-lighting` |
| `threejs-loaders` |
| `threejs-materials` |
| `threejs-postprocessing` |
| `threejs-shaders` |
| `threejs-textures` |
| `agentation` |
| `react-grab` |
| `slides-grab` |
| `stitched-full-page-capture` |
| `chatbot-template` |
| `airship` |
| `moli` |
| `lightpanda` |
| `design-taste-frontend` |
| `impeccable` |
| `higgsfield-websites` |
| `stagehand` |
| `helix-foundry` |
| `pg-jev` |
| `orionbelt-ontology-builder` |
| `open-ontologies` |
| `semantica` |
| `utopia` |
| `pixeltable` |
| `turbovec` |
| `pixelrag` |
| `superdesign` |
| `better-design` |
| `design-taste` |
| `canvas-ui` |
| `paper-shaders` |
| `ui-layouts` |
| `hyperiux` |
| `motion-primitives` |
| `cursify` |
| `trickle-ui` |
| `browser-use` |
| `modern-web-guidance` |
| `affectui` |
| `open-intelligent-ui` |
| `solid-glass` |
| `vercel-agent-ui` |
| `chrome-devtools-mcp` |
| `threejs-cinematic-scenes` |
| `playwright` |
| `auto-ontology` |
| `a7s-builder` |
| `ui-ux-pro-max` |
| `react-three-fiber` |
| `pixijs` |
| `ontology-anything` |
| `ontology-playground` |
| `frontend-design` |
| `magicui` |
| `scroll-craft` |
| `threeui` |
| `morphicons` |
| `pattern-craft` |
| `flexoki` |
| `figma-to-code` |
| `three-geospatial` |
| `spark` |
| `open-3d-skills` |

</details>

### 🏗 Infrastructure (39)

Subcategories: `deployment` (3), `environment` (2), `observability` (4), `security` (13), `cloud-data` (10), `automation` (0), `tooling` (7)

<details>
<summary>Show Infrastructure skills</summary>

| Skill |
|---|
| `deployment-automation` |
| `vercel-deploy` |
| `environment-setup` |
| `system-environment-setup` |
| `log-analysis` |
| `monitoring-observability` |
| `openocta` |
| `security-best-practices` |
| `strix` |
| `firebase-cli` |
| `unity-cli` |
| `genkit` |
| `looker-studio-bigquery` |
| `zurp` |
| `ai-knowledge-management-platform` |
| `knowledge-catalog` |
| `cocoindex` |
| `pmtiles` |
| `vespa` |
| `langfuse` |
| `artex` |
| `rete` |
| `safe-anything` |
| `gguf-radar` |
| `promptfoo` |
| `skills-janitor` |
| `skillspector` |
| `claude-code-router` |
| `claude-squeeze` |
| `snyk-agent-scan` |
| `basinkv` |
| `kiri` |
| `agentic-attack-detections` |
| `claude-bughunter` |
| `gembridge` |
| `gggateway` |
| `security-audit-skill` |
| `unity-ontology` |
| `cve-mcp-server` |

</details>

### 🎮 Game (88)

Subcategories: `client` (15), `web` (9), `server` (1), `design-ui` (11), `audio` (1), `animation` (6), `motion-vfx` (6), `sprite-image` (4), `art-resources` (9), `storytelling` (0), `tooling` (18), `qa-performance` (6), `release` (2)

<details>
<summary>Show Game skills</summary>

| Skill |
|---|
| `implement-fog-of-war` |
| `unity-gamedev-skill-pack` |
| `agentic-gamedev-skills` |
| `web-game-development` |
| `bmad-gds` |
| `open-design-game-ui-concept` |
| `open-design-game-ui-handoff` |
| `open-design-game-ui-takeover` |
| `rfxgen` |
| `animato` |
| `unirig` |
| `dalamud-vfx-editor` |
| `game-vfx` |
| `perfectpixel` |
| `underworld-overseer-save-mapper` |
| `godogen` |
| `game-build-log-triage` |
| `game-demo-feedback-triage` |
| `game-performance-profiler` |
| `wai-play` |
| `game-ci-cd-pipeline` |
| `steam-store-launch-ops` |
| `unity-technologies-skills` |
| `multiplayer-game-architecture` |
| `game-design-theory` |
| `game-feel` |
| `game-ui-ux` |
| `awesome-gamedev-agent-skills` |
| `jolt-physics` |
| `terrain3d` |
| `material-maker` |
| `effekseer` |
| `godot-voxel-tools` |
| `recast-navigation` |
| `ozz-animation` |
| `the-forge` |
| `meshoptimizer` |
| `fastnoise2` |
| `donchitos-game-studios` |
| `gamefactory-3a` |
| `arnis` |
| `unity-skills` |
| `blender-skills` |
| `scenario-skills` |
| `threejs-game-skills` |
| `mengto-game-skills` |
| `video-to-game` |
| `threejs-ability-casting` |
| `isometric-voxel-builder` |
| `game-perf` |
| `sprite-gen` |
| `mono-pix` |
| `motion2mixamo` |
| `unimate` |
| `3d-vibe-coding` |
| `opengame` |
| `3ds-max-modeling-suite` |
| `game-anything` |
| `pixelcore` |
| `godot` |
| `unity-mcp` |
| `godot-ai` |
| `unreal-engine-skills` |
| `pixelfx` |
| `blender-gamedev-skills` |
| `phaser` |
| `rapier` |
| `universal-modder` |
| `ohmygame` |
| `dsh-game-studio` |
| `experience-engine` |
| `build-world` |
| `game-balance-check` |
| `game-economy-designer` |
| `headless-game-balance` |
| `mechflow` |
| `geevo-game-economies` |
| `machinations-game-economy` |
| `playcanvas` |
| `babylonjs` |
| `bevy` |
| `three-quarks` |
| `filament` |
| `mesh2motion` |
| `meshlab` |
| `infinigen` |
| `dream-textures` |
| `polyhavenassets` |

</details>

### 🎬 Creative Media (73)

Subcategories: `image` (14), `video` (27), `motion` (9), `audio` (4), `presentation` (1), `diagram` (3), `design` (13), `capture` (0), `storytelling` (2)

<details>
<summary>Show Creative Media skills</summary>

| Skill |
|---|
| `aura-asset-images` |
| `generate-reference-inspired-brand-worlds` |
| `god-tibo-imagen` |
| `paperbanana` |
| `unsplash-asset-images` |
| `browser-video-recording` |
| `gbro-collage-broll` |
| `opencut` |
| `video-production` |
| `filmcraft` |
| `video-shotcraft` |
| `video-to-superprompt` |
| `vox-director` |
| `video-motion-previs` |
| `elevenlabs-tts` |
| `presentation-builder` |
| `drawio` |
| `open-design` |
| `blender-mcp` |
| `webtoon-harness` |
| `palmier-pro` |
| `openstory` |
| `drama-skills` |
| `openmontage` |
| `open-generative-ai` |
| `higgsfield-generate` |
| `higgsfield-marketplace-cards` |
| `higgsfield-product-photoshoot` |
| `higgsfield-soul-id` |
| `higgsfield-youtube-thumbnail` |
| `higgsfield-video-explainer` |
| `higgsfield-brandkit` |
| `shopping-shorts` |
| `video-use` |
| `autoclip` |
| `moneyprinter-turbo` |
| `opencreator` |
| `voicestudio` |
| `diagram-design` |
| `artcraft` |
| `motionmaxxing` |
| `3dviz-pro-max` |
| `inkworks` |
| `waifu2x-vulkan` |
| `h3-creator-studio` |
| `captae` |
| `agentnative-v2` |
| `video-watermark-remover` |
| `ai-nsfw-art-generator` |
| `ai-youtube-shorts-generator` |
| `comfyui` |
| `sculta` |
| `rust-blender-mcp` |
| `langcore-live2d-studio` |
| `machinas-ugc-studio` |
| `ace-step` |
| `banana3-25d-parallax` |
| `ai-vision-lab` |
| `unrender` |
| `baku` |
| `banana3-3d-poster` |
| `awesome-muse-prompts` |
| `cpp-motion-guide` |
| `remotion-best-practices` |
| `manim` |
| `motion-canvas` |
| `theatre-js` |
| `cinetic` |
| `departure-mono` |
| `fluentui-emoji` |
| `app-store-screenshots` |
| `tonejs` |
| `openmoonray` |

</details>

### ⌨️ CLI Tools (61)

Subcategories: `developer-cli` (14), `ai-cli` (26), `media-cli` (1), `automation-cli` (11), `search-cli` (8), `benchmark-cli` (1)

<details>
<summary>Show CLI Tools skills</summary>

| Skill |
|---|
| `context7` |
| `soup` |
| `caveman` |
| `ccpi-marketplace` |
| `cli-anything` |
| `ghgrab` |
| `jeo-skill` |
| `pretext` |
| `aider-cli-workflow` |
| `claudekit` |
| `fabric` |
| `ooo` |
| `open-code-review` |
| `zeude` |
| `compresso` |
| `codeflow` |
| `graphify` |
| `headroom` |
| `npm-git-install` |
| `okf` |
| `rtk` |
| `tokhub` |
| `scrapling` |
| `agent-reach` |
| `scrapingant-web-fetch` |
| `semble` |
| `zvec-grep` |
| `x-twitter-scraper` |
| `hyperfine-benchmarking` |
| `codeburn` |
| `mole` |
| `mcp-server-sv-number` |
| `zeroshot` |
| `k-skill-setup` |
| `jevgrep` |
| `openrig` |
| `uzu` |
| `context-mode` |
| `rea` |
| `llmfit` |
| `hyper-extract` |
| `leann` |
| `google-maps-scraper` |
| `gitingest` |
| `craft-anything` |
| `connectonion` |
| `flide` |
| `indra` |
| `happy` |
| `jarrodwatts-hud` |
| `ccusage` |
| `walle` |
| `zword` |
| `all-uncensored-ai` |
| `strata` |
| `awesome-free-fable` |
| `agent-desktop` |
| `agent-browser` |
| `herdr` |
| `stardive` |
| `rustyard` |

</details>

### 🤖 AI & Agents (114)

Subcategories: `orchestration` (36), `agent-frameworks` (29), `skill-authoring` (7), `evaluation` (10), `memory` (11), `planning-review` (13), `discovery` (6), `prompting` (2)

<details>
<summary>Show AI &amp; Agents skills</summary>

| Skill |
|---|
| `bmad` |
| `deep-dive` |
| `deepinit` |
| `spec-kit` |
| `ecc` |
| `microsoft-agent-framework` |
| `openai-agents-python` |
| `goalflow` |
| `openexecutive` |
| `article-prompts-to-skills` |
| `skill-standardization` |
| `upskill` |
| `write-a-skill` |
| `langsmith` |
| `opik` |
| `skill-autoresearch` |
| `nvidia-skill-evaluator` |
| `kadath` |
| `mex` |
| `bmad-idea` |
| `grill-me` |
| `grill-with-docs` |
| `plannotator` |
| `survey` |
| `to-tickets` |
| `to-spec` |
| `triage` |
| `openspace` |
| `agentic-skills` |
| `prompts-chat` |
| `find-skills` |
| `mcp-builder` |
| `ask-matt` |
| `grilling` |
| `setup-matt-pocock-skills` |
| `to-questionnaire` |
| `wayfinder` |
| `writing-for-agents` |
| `agent-guardrails` |
| `agent-system-design` |
| `agent-tool-routing` |
| `reflexion-pattern` |
| `agent-manager` |
| `langchain-fundamentals` |
| `langchain-middleware` |
| `langchain-rag` |
| `langchain-dependencies` |
| `langgraph-fundamentals` |
| `langgraph-persistence` |
| `langgraph-human-in-the-loop` |
| `deep-agents-core` |
| `deep-agents-memory` |
| `deep-agents-orchestration` |
| `langchain-bmad` |
| `a2a-protocol` |
| `agent-benchmarking` |
| `agent-observability` |
| `multi-agent-eval-harness` |
| `agent-memory-architecture` |
| `okf-agent-memory` |
| `agent-workflow` |
| `agent-principles` |
| `paperclip` |
| `jev-control-plane` |
| `anyjev` |
| `typesafe-computer-use` |
| `jev-ultrafast` |
| `agentic-graphrag-blueprint` |
| `memmachine` |
| `memori` |
| `memsearch` |
| `harness2` |
| `ruflo` |
| `agent-beacon` |
| `agent-s` |
| `aidlc-workflows` |
| `revfactory-harness` |
| `elephant-goldfish-model` |
| `kagent` |
| `trulens` |
| `fastmcp` |
| `canyonos` |
| `agent-substrate` |
| `thedotmack-mem` |
| `superpowers` |
| `gstack` |
| `official-agent-skills` |
| `wshobson-agents` |
| `freellm-router` |
| `rollerskate-robot` |
| `gemini-trading-agents` |
| `crypto-ai-trading-bot` |
| `rpocket-agentower` |
| `ai-api-proxy` |
| `gemini-pro-engine` |
| `signal-ai-chatbot` |
| `memochka-telegram-bot` |
| `token-optimizer` |
| `gora` |
| `how-agentic` |
| `sleepytoken` |
| `awesome-free-ai-apis` |
| `vlx-decide` |
| `awesome-chatgpt-trading` |
| `ai-api-gateway-rankings` |
| `mirabase` |
| `openmausbot` |
| `google-skills` |
| `anydive` |
| `lowb` |
| `openbot` |
| `lokospace` |
| `freefall` |
| `funes` |

</details>

### 🧰 Engineering (39)

Subcategories: `code-quality` (18), `testing` (6), `architecture` (8), `documentation` (2), `code-navigation` (5)

<details>
<summary>Show Engineering skills</summary>

| Skill |
|---|
| `audit-reference-originality` |
| `audit-verify-explain-grade-5` |
| `code-refactoring` |
| `code-review` |
| `debugging` |
| `diagnosing-bugs` |
| `github-repo-candidate-quality-gate` |
| `migrate-to-shoehorn` |
| `performance-optimization` |
| `performance-profiling` |
| `scaffold-exercises` |
| `tdd` |
| `testing-strategies` |
| `improve-codebase-architecture` |
| `zoom-out` |
| `nightrun` |
| `changelog-maintenance` |
| `technical-writing` |
| `codebase-search` |
| `codebase-design` |
| `domain-modeling` |
| `implement` |
| `prototype` |
| `codebase-memory-mcp` |
| `ponytail` |
| `rust-anything` |
| `fast-anything` |
| `mobile-agent-testers` |
| `serena` |
| `llm-asm` |
| `ephyra` |
| `codekb` |
| `100x-engineer` |
| `keploy` |
| `likec4` |
| `rattle` |
| `spannercg` |
| `pdd-kit` |
| `skylos` |

</details>

### 🔭 Research & Analysis (29)

Subcategories: `academic` (5), `web-research` (5), `data-analysis` (7), `experimentation` (5), `benchmarking` (3), `intelligence` (4)

<details>
<summary>Show Research &amp; Analysis skills</summary>

| Skill |
|---|
| `academic-research` |
| `research-paper-writing` |
| `scientific-agent-skills` |
| `deep-research` |
| `heretic` |
| `data-analysis` |
| `pattern-detection` |
| `autoresearch` |
| `scientific-llm-benchmarks` |
| `agent-pulse` |
| `research` |
| `korean-patent-search` |
| `fineenvs` |
| `mi-orchestration` |
| `image-to-github-repo` |
| `minimind` |
| `new-term-radar` |
| `last30days` |
| `opencompass` |
| `pequalnp-proofs` |
| `biosignal-llm-rl` |
| `aigc-paper-rewrite` |
| `smartgrow-plant-monitor` |
| `pokerwise-ai-trainer` |
| `es-ine-mcp` |
| `jastxmarket` |
| `open-recursion` |
| `worldaakit` |
| `rustworkx` |

</details>

### 📣 Business (73)

Subcategories: `marketing` (7), `support` (2), `publishing` (1), `pm-toolkit` (5), `pm-discovery` (13), `pm-strategy` (12), `pm-execution` (12), `pm-market-research` (7), `pm-analytics` (3), `pm-go-to-market` (6), `pm-growth` (5)

<details>
<summary>Show Business skills</summary>

| Skill |
|---|
| `marketing-automation` |
| `write-like-meng-on-x` |
| `x-bookmark-quote-posts` |
| `customer-email-draft-threads` |
| `customer-support-verification` |
| `yuwen-publish-precheck` |
| `youtube-growth-playbook-2026` |
| `pm-skills` |
| `draft-nda` |
| `grammar-check` |
| `privacy-policy` |
| `review-resume` |
| `analyze-feature-requests` |
| `brainstorm-experiments-existing` |
| `brainstorm-experiments-new` |
| `brainstorm-ideas-existing` |
| `brainstorm-ideas-new` |
| `identify-assumptions-existing` |
| `identify-assumptions-new` |
| `interview-script` |
| `metrics-dashboard` |
| `opportunity-solution-tree` |
| `prioritize-assumptions` |
| `prioritize-features` |
| `summarize-interview` |
| `ansoff-matrix` |
| `business-model` |
| `lean-canvas` |
| `monetization-strategy` |
| `pestle-analysis` |
| `porters-five-forces` |
| `pricing-strategy` |
| `product-strategy` |
| `product-vision` |
| `startup-canvas` |
| `swot-analysis` |
| `value-proposition` |
| `brainstorm-okrs` |
| `create-prd` |
| `dummy-dataset` |
| `job-stories` |
| `outcome-roadmap` |
| `pre-mortem` |
| `prioritization-frameworks` |
| `stakeholder-map` |
| `summarize-meeting` |
| `test-scenarios` |
| `user-stories` |
| `wwas` |
| `competitor-analysis` |
| `customer-journey-map` |
| `market-segments` |
| `market-sizing` |
| `sentiment-analysis` |
| `user-personas` |
| `user-segmentation` |
| `ab-test-analysis` |
| `cohort-analysis` |
| `sql-queries` |
| `beachhead-segment` |
| `competitive-battlecard` |
| `growth-loops` |
| `gtm-motions` |
| `gtm-strategy` |
| `ideal-customer-profile` |
| `marketing-ideas` |
| `north-star-metric` |
| `positioning-ideas` |
| `product-name` |
| `value-prop-statements` |
| `moneyprinter-v2` |
| `garimpo` |
| `caldrin-search-oss` |

</details>

### 🔧 Utilities (34)

Subcategories: `knowledge` (9), `files` (5), `git` (4), `workspace` (4), `project-management` (5), `productivity` (4), `general` (3)

<details>
<summary>Show Utilities skills</summary>

| Skill |
|---|
| `lapian-notes` |
| `llm-wiki` |
| `repo-knowledge-wiki` |
| `notebooklm` |
| `obsidian-mind` |
| `obsidian-second-brain` |
| `opencontext` |
| `file-organization` |
| `git-guardrails-claude-code` |
| `git-submodule` |
| `git-workflow` |
| `game-sounds` |
| `sprint-retrospective` |
| `standup-meeting` |
| `task-estimation` |
| `task-planning` |
| `google-workspace` |
| `watermarks-remover` |
| `solo-skills` |
| `eli5` |
| `handoff` |
| `resolving-merge-conflicts` |
| `teach` |
| `wait-what` |
| `wizard` |
| `hwp` |
| `rhwp-advanced` |
| `rhwp-edit` |
| `rowboat` |
| `mroffice` |
| `beads` |
| `orca` |
| `cc-switch` |
| `alma` |

</details>


---

## 🛠 For maintainers

| Path | Contents |
|---|---|
| `.agent-skills/` | Skill folders, `skills.json` (source of truth) and the generated `skills.toon` |
| `install.sh` · `setup-all-skills-prompt.md` | One-line installer and the agent-led setup guide |
| `scripts/` | Catalog validation, projection generation, changelog and regression tests |
| `jev/` | Optional Jev control-plane source |
| `changelog/` | Monthly release notes (English and Korean) |
| `assets/` | README visuals (Gemini-generated; provenance in `assets/readme-visuals.json`) |

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/generate-catalog-projections.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/generate-catalog-projections.py --check
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate-catalog-projections.py --strict-links
PYTHONDONTWRITEBYTECODE=1 python3 scripts/repair-skill-frontmatter.py --check
PYTHONDONTWRITEBYTECODE=1 python3 flatten_skills.py --dry-run
PYTHONDONTWRITEBYTECODE=1 python3 scripts/changelog.py check
```

The manifest `.agent-skills/skills.json` is authoritative. Edit metadata there, never hand-edit README category projections; regenerate them and run the checks above with `PYTHONDONTWRITEBYTECODE=1` (`python3 -B`) so `.agent-skills/` never retains `__pycache__` or `.pyc` artifacts. The flat skill layout must remain `.agent-skills/<name>/SKILL.md`. Upstream sources and licenses for adapted skills are listed in [docs/attribution.md](docs/attribution.md).

## 🤝 Related projects

| Project | Role |
|---|---|
| [jeo-code](https://github.com/akillness/jeo-code) | Coding agent that loads skills from the shared root |
| [gajae-code (GJC)](https://github.com/akillness/gajae-code) | Agent runtime with its own native skills root |

---

<!-- WHATS-NEW:START -->

## 🆕 What's New in v2026-12-27

| Change | Details |
|--------|---------|
| **CVE MCP Server vulnerability & threat-intelligence operator (`cve-mcp-server`, `630 skills total`)** | Audited all 66 tracked files (`65` text/empty, `1` PNG `assets/banner.png`) of [`mukul975/cve-mcp-server`](https://github.com/mukul975/cve-mcp-server) at `d666bac3743574cecc98bcbf524558c2bf0d8e61` (`2026-06-22T18:51:48+02:00`, `pyproject.toml` `0.2.0`, `6` commits ahead of `v0.2.0` at `8aa997e1`, `Apache-2.0` per root `LICENSE` vs stale `MIT` classifier/README metadata; `0` `security-lint-skills.py` findings, `0` IOCs/hidden Unicode/native OS binaries/subprocess/eval/exec/telemetry; zero vendored code or secrets) and added [`cve-mcp-server`](.agent-skills/cve-mcp-server/SKILL.md) (`infrastructure` / `security`, `629 -> 630`). Documents AST-verified `28` `@mcp.tool()` tools (led by `triage_cve`), `3` resources (incl. `manifest://tool-hash`), `3` prompts, and `21` wired + `2` unwired v0.2.0 APIs (`23` implemented vs README's `24`), README tool/env-var drift, zero MCP `sampling/createMessage`, stdio default vs loopback-only HTTP (`HOST=127.0.0.1`), local env-var key hygiene and `load_dotenv()` CWD trust, partial `validate_ip_address` / unwired SSRF helper caveats, independent-verification guardrails for risk scores and SSVC v2, new `vulnerability-and-threat-intel` relationship group, 12 SHA-256 digests in `references/source.json`, and `scripts/test_cve_mcp_server_skill.py`. |
| **Funes cross-agent session memory operator (`funes`, `629 skills total`)** | Audited all 167 files (`163` text, `4` visual docs assets) of [`huggingface/funes`](https://github.com/huggingface/funes) at `3d02a042dc17d7af27f290b11220755cc63b2824` (`2026-12-16T08:52:58Z`, `Cargo.toml` `1.15.0+dev`, `24` commits ahead of `v1.15.0` at `aab6d52d`, `Apache-2.0`; `0` `security-lint-skills.py` findings, `0` IOCs/webhooks/credential exfil/hidden Unicode/native OS binaries; zero vendored code/models) and added [`funes`](.agent-skills/funes/SKILL.md) (`ai-agents` / `memory`, `628 -> 629`). Covers manual `SHA256SUMS` verification and pinned Rust `1.99.1` source builds without pipe-to-shell, single-binary Lance verbatim recall with local BLAS/Metal/CUDA embeddings & reranking, fail-closed TruffleHog push gate (exit `2`) / local-only `funes scrub` / unredacted local vs redacted remote `funes export`, read-only stdio `funes mcp` (`deny_unknown_fields`), untrusted third-party memory prompt-injection hygiene, `DO_NOT_TRACK=1`/`FUNES_NO_TELEMETRY=1`, extended `knowledge-and-agent-memory`, 12 SHA-256 digests in `references/source.json`, and `scripts/test_funes_skill.py`. |

## 🆕 What's New in v2026-12-26

| Change | Details |
|--------|---------|
| **Freefall voice-and-screen desktop agent operator (`freefall`, `628 skills total`)** | Audited all 1,155 files (`1,118` text, `37` binary) of [`walidboulanouar/freefall`](https://github.com/walidboulanouar/freefall) at `855d3eeb535fd69f07bb223c2dac695e5e71addf` (`2026-12-26T11:36:10Z`, source `0.3.1`, latest release `v0.3.2` on diverged commit `23c2f77a`, `MIT` — `Copyright (c) 2026 Freefall contributors`; `0` `security-lint-skills.py` findings, `0` IOCs/webhooks/credential exfil/hidden Unicode in non-test files/native OS binaries; 21 visual assets + 16 `.wav` voice fixtures; zero vendored code/models) and added [`freefall`](.agent-skills/freefall/SKILL.md) (`ai-agents` / `agent-frameworks`, `627 -> 628`). Covers official-release `SHA256SUMS` + `gh attestation verify` and look-alike rejection, Apple silicon / ad-hoc signing / OS permission targets, Private mode / local ONNX & `whisper-local` STT / password-blackout gaps / `CWD_CONFIG_UNTRUSTED` / double-Esc kill switch, loopback bearer-authenticated `freefall mcp`, extended `computer-use-agents`, 12 SHA-256 digests in `references/source.json`, and `scripts/test_freefall_skill.py`. |

## 🆕 What's New in v2026-12-25

| Change | Details |
|--------|---------|
| **Trending 10 security-filtered operators (`alma`, `lokospace`, `627 skills total`)** | Audited 10 GitHub candidates fail-closed across 5 gates (`2` accepted, `8` rejected; zero upstream source/binaries vendored), expanding the catalog from 625 to 627: [`alma`](.agent-skills/alma/SKILL.md) (`utilities` / `workspace`, [`yetone/alma`](https://github.com/yetone/alma) @ `ffd0e5582181b2c25b0d8188d705ff0a19fac1bd`, `v0.4.3041`, `MIT` plus disclosed third-party notices incl. `@strudel/web` `AGPL-3.0-or-later` and `elkjs` `EPL-2.0`; 14,819 files audited cleanly, gating `scripts/patch-ai-clone.mjs`, opt-in browser cookie import, `alma-macos-window.node`, and `RELAY_TOKEN_SECRET`), and [`lokospace`](.agent-skills/lokospace/SKILL.md) (`ai-agents` / `orchestration`, [`xingrui7878-crypto/LokoSpace-AI-Desktop`](https://github.com/xingrui7878-crypto/LokoSpace-AI-Desktop) @ `46dc68ce6575986cedfb0352192add4506f276a1`, `@lokospace/sdk` v`3.9.0`, `MIT` SDK/starter only with closed-source Desktop binary & hosted `https://mcp.sheverai.com/mcp` explicitly separated; 194 files audited cleanly). Rejected fail-closed: `uncensored-ai-photo-video-generators`, `ai-pentest`, `deepseek-pojia`, `AI-Image-Video-Generator`, `PawMuse`, `ai-model-access-guide`, `awesome-geo-benchmarks`, and `fuckAIGC`. Adds `trending-10-security-filtered-operators` bundle, `multi-agent-desktop-workspaces` group, extends `coding-agent-worktree-orchestrators`, 12 SHA-256 digests per skill, and `scripts/test_trending_10_security_filtered_skills.py`. |

## 🆕 What's New in v2026-12-24

| Change | Details |
|--------|---------|
| **SpannerCG enterprise code graph operator (`spannercg`, `625 skills total`)** | Audited all 652 files of [`cloudspannerecosystem/spannercg`](https://github.com/cloudspannerecosystem/spannercg) at `e647ecc3732369f3ac5bdcbfcb592a780374b997` (`2026-12-22T22:48:43Z`, `@google-cloud/spannercg` v`0.1.19`, `MIT` — `Copyright (c) 2026 Google LLC` & `Copyright (c) 2026 Colby Mchenry`; `0` IOCs, `0` hidden Unicode tag/BiDi controls, `0` obfuscated loaders, `0` native OS binaries; 3 PNGs + 29 tree-sitter `.wasm` parsers; zero vendored code/plugins) and added [`spannercg`](.agent-skills/spannercg/SKILL.md) (`engineering` / `code-navigation`, `624 -> 625`). Covers engineer read-only (`using-spannercg.md`) vs platform writer/admin (`repo-management.md`) separation, Cloud Spanner Enterprise billing & Terraform Mode B least-privilege IAM/WIF/Cloud Run sync boundaries, local Spanner Omni loopback dev mode, overlap disambiguation vs `graphify`/`codebase-memory-mcp`/`codeflow`/`jeox`/`zvec-grep`/`serena`/`codekb`, new `code-graph-navigation` relationship group, extended `ontology-and-code-graphs`, 12 SHA-256 digests in `references/source.json`, and `scripts/test_spannercg_skill.py`. |
| **Game balance & economy operators (`game-balance-economy`, `624 skills total`)** | Audited all 6 game balance and economy targets (`0` IOCs/Unicode tag/BiDi/binaries/unpinned installers; full file scans on low-star repos `headless-game-balance`, `mechflow`, and `GEEvo-game-economies`) and added 6 operator skills (`618 -> 624`), weaving target-experience formula reverse-engineering, decoupled config tables, seeded Monte Carlo quantiles, parameter sweeps, and CI/CD boundary checks in original English prose: [`game-balance-check`](.agent-skills/game-balance-check/SKILL.md) and [`game-economy-designer`](.agent-skills/game-economy-designer/SKILL.md) (`NVlabs/Skill2Env` @ `8cef4ae`, `MIT AND Apache-2.0` — `AlterLab-IEU/AlterLab_GameForge` MIT origin + Skill2Env Apache-2.0), [`headless-game-balance`](.agent-skills/headless-game-balance/SKILL.md) (`nitzangames/headless-game-balance` @ `0b0a759`, `MIT`, all 5 files audited), [`mechflow`](.agent-skills/mechflow/SKILL.md) (`Yalton/mechflow` @ `feea59b`, `MIT`, all 276 files audited; loopback no-auth server & AST evaluator), [`geevo-game-economies`](.agent-skills/geevo-game-economies/SKILL.md) (`FlorianRupp/GEEvo-game-economies` branch `master` @ `89485fd`, `MIT`, all 13 files audited; `pickle.load` and `np.random.randint(1)` caveats), and [`machinations-game-economy`](.agent-skills/machinations-game-economy/SKILL.md) (`machinations.io/selected-models/game-economy`, `Proprietary` SaaS Terms effective `2026-12-08`, free Community CC0-1.0, official OAuth MCP `https://my.machinations.io/mcp`, zero fake GitHub pins). Adds `game-balance-economy` bundle, `game-balance-and-economy` relationship group, and `scripts/test_game_balance_economy_skills.py`. |

## 🆕 What's New in v2026-12-23

| Change | Details |
|--------|---------|
| **Design studio 15 operators (`design-studio-15`, `618 skills total`)** | Audited all 15 design-studio repositories (`0` IOCs/Unicode tag/malicious loaders). Preserved 4 already-covered skills untouched (`design-taste-frontend` pinned `ccbc156` vs HEAD `bada7b7`, +1,957 commits behind; `open-design` unpinned / legacy `MIT` vs live `Apache-2.0`; `superdesign` `superdesigndev/superdesign-skill` @ `f9f05cd` up-to-date, superseding unmaintained AGPL-3.0+Enterprise `superdesigndev/superdesign`; `react-bits` unpinned / live `MIT + Commons Clause v1.0`) and added 11 missing source-pinned operator skills (`607 -> 618`): [`frontend-design`](.agent-skills/frontend-design/SKILL.md) (`anthropics/skills` subpath `skills/frontend-design` @ `719bc4d`, `Apache-2.0`), [`magicui`](.agent-skills/magicui/SKILL.md) (`magicuidesign/magicui` @ `1371278`, `MIT`), [`scroll-craft`](.agent-skills/scroll-craft/SKILL.md) (`nateherkai/scroll-craft` @ `75d81f7`, `MIT`), [`threeui`](.agent-skills/threeui/SKILL.md) (`MengTo/threeui` @ `68802d5`, `MIT` Community only; Pro/Beta excluded; `OFL-1.1` fonts), [`morphicons`](.agent-skills/morphicons/SKILL.md) (`guillermolg00/morphicons` @ `8c3e3c7`, `MIT`), [`pattern-craft`](.agent-skills/pattern-craft/SKILL.md) (`megh-bari/pattern-craft` @ `1550af7`, `MIT`, JSX + Tailwind only), [`flexoki`](.agent-skills/flexoki/SKILL.md) (`kepano/flexoki` @ `8d723ba`, `MIT`), [`departure-mono`](.agent-skills/departure-mono/SKILL.md) (`rektdeckard/departure-mono` @ `75152a3`, `MIT AND OFL-1.1`), [`fluentui-emoji`](.agent-skills/fluentui-emoji/SKILL.md) (`microsoft/fluentui-emoji` @ `1ffb34c`, `MIT`, sparse-checkout/CDN only), [`app-store-screenshots`](.agent-skills/app-store-screenshots/SKILL.md) (`ParthJadhav/app-store-screenshots` @ `6c45ef6`, `MIT`, `capture-iphone-duo.sh` eval/Accessibility caveat), and [`figma-to-code`](.agent-skills/figma-to-code/SKILL.md) (`bernaferrari/FigmaToCode` @ `d279a71`, `GPL-3.0-only` strict copyleft, zero code vendored). Adds `design-studio-stack` relationship group, appends `frontend-design` to `web-design`, keeps `bundles["ui-design-repositories"]` at 10 members, and adds `scripts/test_design_studio_15_skills.py`. |

> 📜 Older entries: [`changelog/en/`](changelog/en/) (monthly files, newest first).

<!-- WHATS-NEW:END -->

---

<div align="center">

If jeo-skills helps you, please ⭐ the repository.

</div>
