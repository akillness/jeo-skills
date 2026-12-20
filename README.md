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

> Generated from `.agent-skills/skills.json` · 600 skills · expand a category to see its skills.

### 🌐 Web (83)

Subcategories: `frontend` (16), `backend` (4), `design` (18), `api` (2), `auth` (1), `data` (14), `testing` (6), `accessibility` (1), `performance` (1), `graphics` (13), `capture` (7)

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

</details>

### 🏗 Infrastructure (37)

Subcategories: `deployment` (3), `environment` (2), `observability` (4), `security` (12), `cloud-data` (9), `automation` (0), `tooling` (7)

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

</details>

### 🎮 Game (72)

Subcategories: `client` (13), `web` (7), `server` (1), `design-ui` (8), `audio` (1), `animation` (5), `motion-vfx` (5), `sprite-image` (4), `art-resources` (6), `storytelling` (0), `tooling` (15), `qa-performance` (5), `release` (2)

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

</details>

### 🎬 Creative Media (66)

Subcategories: `image` (14), `video` (26), `motion` (8), `audio` (3), `presentation` (1), `diagram` (3), `design` (9), `capture` (0), `storytelling` (2)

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

### 🤖 AI & Agents (111)

Subcategories: `orchestration` (35), `agent-frameworks` (28), `skill-authoring` (7), `evaluation` (10), `memory` (10), `planning-review` (13), `discovery` (6), `prompting` (2)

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

</details>

### 🧰 Engineering (36)

Subcategories: `code-quality` (16), `testing` (6), `architecture` (8), `documentation` (2), `code-navigation` (4)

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

</details>

### 🔭 Research & Analysis (28)

Subcategories: `academic` (5), `web-research` (5), `data-analysis` (6), `experimentation` (5), `benchmarking` (3), `intelligence` (4)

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

### 🔧 Utilities (33)

Subcategories: `knowledge` (9), `files` (5), `git` (4), `workspace` (3), `project-management` (5), `productivity` (4), `general` (3)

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

## 🆕 What's New in v2026-12-20

| Change | Details |
|--------|---------|
| **`ui-ux-pro-max` operator + Karpathy 4 principles reference (`600 skills total`)** | Adds source-pinned [`ui-ux-pro-max`](.agent-skills/ui-ux-pro-max/SKILL.md) (`web` / `design`, [`nextlevelbuilder/ui-ux-pro-max-skill`](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) @ `8509e35047841af7ea840330e6b583047bdbb724`, `v2.15.0`, CLI `ui-ux-pro-max-cli@2.5.0`, `MIT` Basic tier; paid Premium at `uupm.cc` excluded), moving the catalog from 599 (`openbot` at `8313de9e9`) to 600 skills and extending `web-design` relationships while keeping `impeccable`, `design-system`, `web-design`, `3dviz-pro-max`, and `bundles["ui-design-repositories"]` untouched; includes 8 SHA-256 digests in `references/source.json`, `<=1536B` `SKILL.toon`, `references/upstream.md`, `evals/evals.json`, offline `scripts/preflight.py`, synchronized docs, and `scripts/test_ui_ux_pro_max_and_karpathy.py`. Absorbs Karpathy's four principles in original non-verbatim prose into `.agent-skills/ponytail/references/karpathy-4-principles.md` ([`multica-ai/andrej-karpathy-skills`](https://github.com/multica-ai/andrej-karpathy-skills) @ `2c606141936f1eeef17fa3043a72095b4765b9c2`, redirected from `forrestchang/andrej-karpathy-skills`, `NOASSERTION` — no root `LICENSE` file; `plugin.json`/`SKILL.md` declares `MIT`) with precedence rules vs `ponytail`/`superpowers`/`agentic-skills` and a 1-line pointer in `ponytail/SKILL.md`. Skips `Understand Anything` (covered by `graphify` and `codekb`). |
| **`openbot` enterprise AI coworker workspace operator (`599 skills total`)** | Adds source-pinned [`openbot`](.agent-skills/openbot/SKILL.md) (`ai-agents` / `orchestration`, [`CopilotKit/openbot`](https://github.com/CopilotKit/openbot) @ `396ae50995f82e5919a21285ab37a74cd205fdfe`, `v1.3.1`, `MIT` app template; CopilotKit Intelligence separately licensed) and extends `paperclip-agent-orchestration`, covering desktop/Docker Compose/Kubernetes Helm (`openbot-bundle` / `openbot`) deployment, AG-UI multi-framework agent harnesses, MCP tools, default management opt-out (`--set openbot.management.enabled=false`), loopback/sandbox isolation, encrypted credentials, and non-rollbackable PostgreSQL upgrades with 6 SHA-256 digests in `references/source.json`, `<=1536B` `SKILL.toon`, `references/upstream.md`, `evals/evals.json`, offline `scripts/preflight.py`, synchronized docs, and `scripts/test_openbot_skill.py`. |
| **Programmatic animation & video operators (`programmatic-animation-video-operators`, `598 skills total`) + 10 animation/renderer references** | Adds 3 source-pinned operator skills while leaving existing `affectui` untouched and naming the Remotion skill `remotion-best-practices` to avoid colliding with local non-catalog `~/.agents/skills/remotion`: [`remotion-best-practices`](.agent-skills/remotion-best-practices/SKILL.md) (`creative-media` / `video`, [`remotion-dev/skills`](https://github.com/remotion-dev/skills) @ `5aa7ec5dea3e3f8dcb97345393b05a4f43648e1a`, `NOASSERTION` / dual-tier Remotion License), [`manim`](.agent-skills/manim/SKILL.md) (`creative-media` / `motion`, [`ManimCommunity/manim`](https://github.com/ManimCommunity/manim) @ `637c86fd63af247eee6adde55fb9280a8e2ac422`, `MIT`), and [`motion-canvas`](.agent-skills/motion-canvas/SKILL.md) (`creative-media` / `motion`, [`motion-canvas/motion-canvas`](https://github.com/motion-canvas/motion-canvas) @ `7b91435c301d530351dcf5ebb91dd139c002e405`, `MIT`). Adds the `programmatic-animation-engines` relationship group, extends `video-production`, enriches references with 10 MIT libraries across `motion-primitives` (`motion`, `anime`, `lottie-web`, `TweenJS`, `shifty`, `ola`, cross-linked from `optimize-web-animations`), `threejs-fundamentals` (`two.js`, `konva`, `lume`, cross-linked from `game-vfx`), and `video-production` (`gifenc`), and adds `scripts/test_animation_skills_option_a.py` plus synchronized docs and `SKILL.toon` projections. |

## 🆕 What's New in v2026-12-19

| Change | Details |
|--------|---------|
| **`rattle` verified language & AnTT operator (`595 skills total`)** | Adds source-pinned [`rattle`](.agent-skills/rattle/SKILL.md) (`engineering` / `code-quality`, [`anthropics/rattle`](https://github.com/anthropics/rattle) @ `3237c1496bb7566637d2bacf51c67d8c984d4e56`, `Apache-2.0`, research preview, not security audited) and the `formal-verification-and-proofs` relationship group (`100x-engineer`, `rattle`), covering the dependently-typed Rust-like language (`rattle/`), Cartesian cubical proof assistant (`antt/`), and formal x86-64/Linux model (`x86-model/`) with 9 SHA-256 digests in `references/source.json` (including upstream `skills/rattle/SKILL.md` and `skills/antt/SKILL.md`), `<=1536B` `SKILL.toon`, `references/upstream.md`, `evals/evals.json`, offline `scripts/preflight.py`, synchronized docs, and `scripts/test_rattle_skill.py`. |
| **Voice agents, Cloudflare builder & Rustyard operators (`voice-agents-builder-and-rustyard-operators`, `594 skills total`)** | Adds 5 source-pinned operator skills (explicitly excluding 5 coordinated zero-code / 18+ adult-affiliate lure repositories: `stefaniaeth2/uncensored-ai-photo-video-generator`, `arkanapatrick/AI-Waifu-Generator`, `erlansandi76/AI-Futa-Manhwa-Generator`, `anbianpatrick/AI-Manga-Girl-Generator`, and `julianpatrick73/Anime-AI-Image-Video-Generator`): [`anydive`](.agent-skills/anydive/SKILL.md) (`jd-opensource/AnyDive`, Apache-2.0 — unified CUA + RUA real-time interruptible voice control across macOS/Windows/AndroidWorld and LIBERO/RoboDojo/ROSWorld), [`a7s-builder`](.agent-skills/a7s-builder/SKILL.md) (`A7s-AI/a7s-builder`, MIT — agent-native Cloudflare Workers/D1/R2/Containers SaaS starter using `cf` CLI, 3 billing gateways, Admin/external MCP, and A7s Analytics), [`lowb`](.agent-skills/lowb/SKILL.md) (`xuliang2024/lowb`, `Lowb.cc Source Available License 1.0` / `NOASSERTION` — non-commercial personal/internal AI subscription price comparison & 170+ API relay heartbeat monitor + procurement CLI), [`stardive`](.agent-skills/stardive/SKILL.md) (`DanielOu1208/stardive`, Apache-2.0 — on-device iOS 27+ Swift voice agent with Dynamic Island, 3s risky-action countdown, and paired `iCTRL` runner), and [`rustyard`](.agent-skills/rustyard/SKILL.md) (`rustyardorg/rustyard`, MIT — open-source Rust app store & package manager with checksum-verified installs, local stdio & remote read-only MCP, and open REST API). Includes `<=1536B` `SKILL.toon`, `references/upstream.md`, SHA-256 `references/source.json`, `evals/evals.json`, offline `scripts/preflight.py`, updated `computer-use-agents` and new `ai-api-pricing-and-discovery` / `rust-developer-ecosystem` relationship groups, synchronized docs, and `scripts/test_voice_agents_builder_and_rustyard_operators.py`. |

## 🆕 What's New in v2026-12-18

| Change | Details |
|--------|---------|
| **jeo workflow hooks verified at runtime, not just on paper** | Live evaluation found the per-prompt workflow mostly inert: the Jev prompt hook went silent whenever the loopback backend was stopped (it discarded the offline Stage-1 shortlist), OpenSpace's gate suggested a skill for 0/25 real Korean/mixed prompts (1.6% of 10,134 logged events), the rtk PreToolUse hook was missing from every Claude config home, and `setup-workspace.py --verify` still passed. Now [`jev/jev-harness.mjs`](jev/jev-harness.mjs) keeps the offline lexical picks on local-only routes (`selection.degraded`, ≤2 picks above `JEV_DEGRADED_MIN_SCORE`=0.72 that the prompt names, never a hosted fallback) and exposes `route-skills --local-only`; [`jev/jev-plugin.mjs`](jev/jev-plugin.mjs) labels them advisory, injects no SKILL body and never caches them; [`route_prompt.py`](.agent-skills/openspace/scripts/route_prompt.py) still checks explicitly invoked skills ranked past the BM25 top 10 (`use X`, `$X`, `X skill`, `X로`; multi-word names); [`scripts/setup-workspace.py`](scripts/setup-workspace.py) registers rtk in `~/.claude`, every Orca profile home and `CLAUDE_CONFIG_DIR` (also on `--global-only`; a staging `--home` never follows an inherited `CLAUDE_CONFIG_DIR`/`ORCA_USER_DATA_PATH`, judged against the passwd home), fails when `rtk init` exits 0 without a hook, and `--verify` adds a `runtime` section (hooks per Claude home, the `local` backend the hook's route chain really uses; `--strict`, opt-in `--probe`); the workflow rule resolves the Jev profile instead of an empty `$JEV_PROFILE`; [`scripts/setup-host-context.py`](scripts/setup-host-context.py) follows CLAUDE.md `@` imports and ignores an inherited `CLAUDE_CONFIG_DIR` in a sandboxed `--home`; [`jev/jev-setup.sh`](jev/jev-setup.sh) re-enables launchd agents a resource guard disabled. |

## 🆕 What's New in v2026-12-17

| Change | Details |
|--------|---------|
| **Jev `gemini-decision` driver (Google Gemini Decisions API, TypeSafe API preserved)** | Adds `JEV_SYSTEMONE_DRIVER=gemini-decision` to [`jev/jev-harness.mjs`](jev/jev-harness.mjs), [`jev/jev-plugin.mjs`](jev/jev-plugin.mjs) (`--backend systemone --driver gemini-decision --key-env GEMINI_API_KEY`), and [`jev/jev-setup.sh`](jev/jev-setup.sh) targeting `https://generativelanguage.googleapis.com/v1beta/decisions` (`gemini-decision-2` default, `x-goog-api-key`, `choiceCap=255`, `maxStateChars=400000`, batched `choice`/`noul`, `validated` attestation support) while keeping TypeSafe AI API (`api` and `systemone/typesafe`) intact; covered by [`jev/gemini-decision.test.mjs`](jev/gemini-decision.test.mjs) and [`jev/plugin.test.mjs`](jev/plugin.test.mjs). |
| **Agentic workers Top-10 operators (`agentic-workers-top10-operators`, `589 skills total`)** | Adds 7 source-pinned operator skills (alongside 3 already-cataloged siblings from the weekly Top-10 roundup: [`official-agent-skills`](.agent-skills/official-agent-skills/SKILL.md) `anthropics/skills`, [`setup-matt-pocock-skills`](.agent-skills/setup-matt-pocock-skills/SKILL.md) `mattpocock/skills`, and [`donchitos-game-studios`](.agent-skills/donchitos-game-studios/SKILL.md) `Donchitos/Claude-Code-Game-Studios`): [`auto-ontology`](.agent-skills/auto-ontology/SKILL.md) (`NVIDIA/auto-ontology`, Apache-2.0 — enterprise semantic graph & Apache Ossie text-to-SQL ontology via MCP/CLI/API), [`agent-desktop`](.agent-skills/agent-desktop/SKILL.md) (`vercel-labs/agent-desktop`, Apache-2.0 — OS accessibility-tree computer-use CLI & C library), [`openmausbot`](.agent-skills/openmausbot/SKILL.md) (`milind-soni/OpenMausBot`, Apache-2.0 — local-first Electron chat-room team of Claude/Codex bots with per-bot VMs), [`agent-browser`](.agent-skills/agent-browser/SKILL.md) (`vercel-labs/agent-browser`, Apache-2.0 — native Rust ref-based browser automation CLI & CDP daemon), [`security-audit-skill`](.agent-skills/security-audit-skill/SKILL.md) (`cloudflare/security-audit-skill`, MIT — six-phase independently verified security audit & threat-model skill), [`google-skills`](.agent-skills/google-skills/SKILL.md) (`google/skills`, Apache-2.0 — official Google & Google Cloud Agent Skills registry), and [`herdr`](.agent-skills/herdr/SKILL.md) (`herdrdev/herdr`, Apache-2.0 — zero-Electron Rust multi-agent terminal runtime across local & SSH machines). Includes `<=1536B` `SKILL.toon`, `references/upstream.md`, SHA-256 `references/source.json`, `evals/evals.json`, offline `scripts/preflight.py`, synchronized docs, and `scripts/test_agentic_workers_top10_operators.py`. |
| **`llmfit` refresh to `v1.1.26` (`582 skills total`)** | Refreshes existing [`llmfit`](.agent-skills/llmfit/SKILL.md) from `v1.1.0` (`4b9fdd9c`) to [`AlexsJones/llmfit`](https://github.com/AlexsJones/llmfit) `v1.1.26` (`acf199869fa85d409fdb2fdc10a8edbd1a5cf922`, MIT), adding multi-node GPU cluster planning (`llmfit cluster init --kubernetes` / `--ray-url` / `cluster.toml`, `cluster plan`, `cluster place`, whole-GPU TP/PP placement, Ray token/plain-HTTP safety boundaries), local-first community benchmark measurements (`✓` vs formula estimates), and `llmfit-web` / `llmfit-desktop` / `llmfit-python` / `skills/llmfit-advisor` coverage while keeping the offline `scripts/preflight.py` contract intact. |

## 🆕 What's New in v2026-12-16

| Change | Details |
|--------|---------|
| **`chrome-devtools-mcp` refresh to `v1.16.0` (`582 skills total`)** | Refreshes existing [`chrome-devtools-mcp`](.agent-skills/chrome-devtools-mcp/SKILL.md) from `v0.21.0` (`faa6c871`) to [`ChromeDevTools/chrome-devtools-mcp`](https://github.com/ChromeDevTools/chrome-devtools-mcp) `v1.16.0` (`57eb74e3c917bbd9965a556230a962f35d92e49a`, `BSD-3-Clause` Chromium `devtools-frontend/for_agents/` mirror), documenting the 8 official bundled debugging skills (`chrome-devtools`, `chrome-devtools-cli`, `a11y-debugging`, `cookie-debugging`, `debug-optimize-lcp`, `inspect-in-devtools`, `memory-leak-debugging`, `troubleshooting`), multi-client plugin channels, Android debugging (`docs/debugging-android.md`), `--slim` reference, and `CHROME_DEVTOOLS_MCP_NO_USAGE_STATISTICS` / `CHROME_DEVTOOLS_MCP_NO_UPDATE_CHECKS` guards, with 8 updated SHA-256 file hashes. |
| **Local coding & video previs operators (`local-coding-and-video-previs-operators`, `582 skills total`)** | Adds 3 source-pinned operator skills (explicitly excluding 6 coordinated zero-code Windows installer lure / jailbreak repositories: `solarlifesolarservices-web/topaz-video-ai-pipeline`, `mdkishere33/topaz-video-enhance-ai`, `mk456359k-ctrl/sora-ai-jailbreak`, `vishnuvardhan118/windsurf-ai-jailbreak`, `Shamshah123/invideo-ai-environment`, `totallynotame123-png/topaz-sharpen-ai-environment`): [`awesome-free-fable`](.agent-skills/awesome-free-fable/SKILL.md) (`RitOnchain/awesome-free-fable`, `MIT AND CC-BY-4.0` — local `Qwen4-35B-A3B-Fable-5-Coding-Distilled-GGUF` + PLE/engram setup on `llama.cpp` for VS Code/OpenCode), [`awesome-muse-prompts`](.agent-skills/awesome-muse-prompts/SKILL.md) (`museaigen/awesome-muse-prompts`, MIT — 106 curated Muse Video & Muse Image prompts across 9 bilingual topics + `data/prompts.json`), and [`cpp-motion-guide`](.agent-skills/cpp-motion-guide/SKILL.md) (`cth9191/cpp-motion-guide`, MIT — local C++ Metal/Direct3D 11 3D camera-move & cut previsualization starter rendering silent 1080p MP4 guides + `WHITEOUT.md` workflow). Includes `<=1536B` `SKILL.toon`, `references/upstream.md`, SHA-256 `references/source.json`, `evals/evals.json`, offline `scripts/preflight.py`, synchronized docs, and `scripts/test_local_coding_and_video_previs_operators.py`. |

> 📜 Older entries: [`changelog/en/`](changelog/en/) (monthly files, newest first).

<!-- WHATS-NEW:END -->

---

<div align="center">

If jeo-skills helps you, please ⭐ the repository.

</div>
