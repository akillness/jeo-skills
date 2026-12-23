---
name: machinations-game-economy
description: >
  Operate the Machinations proprietary web platform (machinations.io, Machinations S.àr.l.,
  Terms effective 2026-12-08) for visual stock-flow game economy diagramming, interactive
  Play/Step runs, hosted Monte Carlo Forecasts, 5 curated public community economy models,
  and the official remote OAuth MCP connector (https://my.machinations.io/mcp). Use when
  studying or building visual Source/Pool/Drain/Converter/Gate/Register/Delay diagrams,
  evaluating Community CC0-1.0 vs private Starter/Pro plan boundaries, or connecting Claude,
  ChatGPT, Cursor, or VS Code to Machinations MCP. Differentiate from mechflow (open-source
  MIT local YAML/MCP tool), geevo-game-economies (MIT Python evolutionary research code),
  headless-game-balance (shipped-code paired-seed harness), game-balance-check, and
  game-economy-designer. Triggers on: machinations, machinations-game-economy, machinations.io,
  Machinations MCP, stock-flow game economy diagram, Monte Carlo Forecast.
allowed-tools: Read Glob Grep Bash
compatibility: Proprietary SaaS web browser platform (machinations.io); optional remote OAuth MCP connector (https://my.machinations.io/mcp) and Pro-plan WSS socket.io API. Offline preflight runs in Python 3.10+.
license: Proprietary
metadata:
  version: "1.0.0"
  source: https://machinations.io/selected-models/game-economy
  source_type: web-platform
  terms_effective_date: "2026-12-08"
  audited_at: "2026-12-24"
---

# Machinations Game Economy (`machinations.io` — Proprietary Web Platform)

Web-platform operator guide for **Machinations** (<https://machinations.io/selected-models/game-economy>), operated by **Machinations S.àr.l.** (Luxembourg) under **Proprietary** Terms of Service effective `2026-12-08`. Unlike GitHub-backed skills, this package intentionally records **no GitHub repository, no commit SHA, and no invented SPDX license** — only verified public URLs, Terms boundaries, and curated reference models.

## When to use this skill

- Studying or prototyping visual stock-flow game economies using Sources, Pools, Sinks/Drains, Converters & Traders, Gates, Registers, Delays & Queues, End Conditions, and state/resource connections.
- Exploring the 5 public curated playable game-economy reference diagrams on `/selected-models/game-economy`: *Tycoon Production & Market Simulation* (55 components), *Iron Metallurgy Pipeline* (55), *Deck Crafting Economy* (49), *Pizza Arcade Idle Pipeline* (38), and *Incremental Torrenting Economy* (33).
- Choosing between interactive **Step**, **Play**, and batch **Forecast** (Monte Carlo) modes and planning Credit / Forecast-thread budgets across Community, Starter, and Pro plans.
- Connecting an AI client (Claude, ChatGPT, Cursor, VS Code) to the official OAuth remote MCP server at `https://my.machinations.io/mcp` or integrating the Pro-plan WSS `socket.io` API / Unity plugin.
- **Sibling Routing**:
  - Open-source MIT, git-versioned YAML + local stdio MCP server and automated exploit search: `mechflow`
  - MIT Python evolutionary graph generation & weight balancing (IEEE CEC 2024): `geevo-game-economies`
  - Deterministic paired-seed simulation against actual shipped game code & JSONL summaries: `headless-game-balance`
  - Holistic balance validation reports and currency/monetization architecture: `game-balance-check` and `game-economy-designer`
  - Qualitative MDA theory and playtest feedback triage: `game-design-theory` and `game-demo-feedback-triage`

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   This validates `references/source.json` offline with zero network calls and reports `runtime_verified=false` (it does not sign in, consume Credits, or scrape `machinations.io`).

2. **Verify confidentiality and Terms boundaries before modeling**:
   - **Community (Free) plan**: Every diagram you create is **public** and dedicated to the public domain under **CC0-1.0** (Terms §9). Anyone may view, Play, embed, or Remix it. **Never model confidential studio economies or unreleased monetization sheets on the free Community plan.**
   - **Starter / Pro plans**: Paid plans support private, invite-only diagrams (§8). Pro plans add team workspaces, unlimited diagram/Play history, and API token generation.
   - **No scraping or cloning (Terms §13–§14)**: Do not scrape, bulk-extract Public Content or Service Content, automate account creation, or build competing services using Machinations interfaces.

3. **Model from target experience and keep formulas inspectable**:
   - Translate target player experience (time to upgrade, resource bottleneck, starvation threshold, inflation ceiling) into explicit Pool caps, Drain rates, Converter recipes, and Register formulas.
   - Separate tuneable levers and custom variables (or Google Sheets / External JSON inputs on supported plans) from static diagram structure so balance iterations stay auditable and diffable.

4. **Use Step, Play, and Forecast (Monte Carlo) systematically**:
   - **Step**: Advance one synchronous step at a time to debug wiring errors, missing activators, or accidental zero-cost loops.
   - **Play**: Watch animated runs interactively (supports `On click` player-action nodes and custom step labels such as Turn, Day, or Round; `1`–`9999` steps).
   - **Forecast**: Run multiple batch plays to inspect outcome spread and bottleneck probabilities (`On click` nodes do not fire in Forecast). Plan Credit usage (`50k` Community / `200k`–`1M` Starter / `4M` Pro) and parallel Forecast threads (`1` / `5` / `20`).

5. **Connect official MCP or Pro API safely (explicit user consent only)**:
   - Register the remote HTTP/OAuth MCP server only when the user explicitly approves account OAuth access:
     ```bash
     claude mcp add --transport http machinations https://my.machinations.io/mcp
     ```
     Complete sign-in and untick unwanted permissions on Machinations' consent page inside `/mcp`.
   - For programmatic `socket.io` over **WSS** (API tokens require a **Pro** plan), never commit User API keys or Diagram Tokens to source control, client builds, or shared configs.

6. **Cross-check visual prototypes in engine CI/CD**:
   - Export confirmed target parameters and invariants into decoupled config tables and verify them against your real codebase with `headless-game-balance` (or open-source YAML/MCP `mechflow` if you need git-tracked CI checks without SaaS Credits).

## Examples

- **Validate web-platform metadata offline**:
  ```bash
  python3 scripts/preflight.py --json
  ```
- **Connect Claude Code to Machinations official OAuth MCP (requires account consent)**:
  ```bash
  claude mcp add --transport http machinations https://my.machinations.io/mcp
  ```

## Best practices

- Never upload confidential commercial game balance data onto the free Community plan (public CC0-1.0 dedication under Terms §9).
- Use `machinations-game-economy` for visual stakeholder communication and rapid diagram prototyping; pair with `mechflow` or `headless-game-balance` for git-versioned CI regression gates.
- Keep `On click` actions documented clearly because they run in interactive Play only and are skipped in batch Forecasts.
- Review Machinations Terms and Pricing pages periodically — plan Credits, thread caps, and effective dates evolve independently of this pinned audit (`2026-12-08`).

## References

- [references/upstream.md](references/upstream.md) — audited platform URLs, Terms §8/§9/§13/§14 boundaries, 5 selected models, pricing/Credit notes, and sibling routing.
- [references/source.json](references/source.json) — structured web-platform metadata (zero fake GitHub repo/commit SHA).
- [scripts/preflight.py](scripts/preflight.py) — offline-only web-platform metadata & local tool check (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — authored routing, CC0-1.0 confidentiality, MCP/API auth, and anti-scraping eval scenarios.
