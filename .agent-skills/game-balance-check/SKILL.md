---
name: game-balance-check
description: >
  Operate the NVlabs/Skill2Env SkillHub game-balance-check workflow (MIT AlterLab_GameForge
  origin inside Apache-2.0 Skill2Env) for validating game balance, tuning faucet/sink economies,
  auditing progression curves, calibrating difficulty scaling, and pacing rewards with seeded
  Monte Carlo validation. Use when checking win-rate targets, dominant strategies, grind walls,
  inflation, power creep, progression cliffs, or pre-release balance passes from decoupled config
  tables and target player experience. Differentiate from game-economy-designer (currency and
  monetization architecture), headless-game-balance (paired-seed simulator contract and JSONL
  summarizer), mechflow (YAML/MCP systems graph analysis), geevo-game-economies (evolutionary
  edge-weight search), machinations-game-economy (proprietary web diagramming), and
  game-design-theory (qualitative MDA/hypothesis framing). Triggers on: game-balance-check,
  balance validation, progression curve audit, difficulty scaling, reward pacing, Monte Carlo
  balance check.
allowed-tools: Read Glob Grep Bash
compatibility: Stack-neutral balance validation workflow; no upstream installer or runtime required. Offline preflight runs in Python 3.10+.
license: MIT AND Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/NVlabs/Skill2Env
  upstream_commit: 8cef4aeeb1e859a9ea9b8963e13af981672724fe
  upstream_subpath: SkillHub/skills/game-balance-check
  pinned_at: "2026-12-24"
---

# Game Balance Check (`NVlabs/Skill2Env` — `SkillHub/skills/game-balance-check`)

Source-pinned operator guide for the `SkillHub/skills/game-balance-check` subpath of `NVlabs/Skill2Env` (commit `8cef4aeeb1e859a9ea9b8963e13af981672724fe`). The skill content originates from `AlterLab-IEU/AlterLab_GameForge` (`MIT`, preserved under `SkillHub/licenses/AlterLab-IEU/AlterLab_GameForge/97268169893f/LICENSE`), while the hosting `NVlabs/Skill2Env` repository is `Apache-2.0`. Zero upstream markdown text is vendored into `jeo-skills`.

## When to use this skill

- Running a structured balance audit across currencies, faucets, sinks, progression milestones, difficulty curves, and reward schedules.
- Reverse-engineering numerical formulas from a target player experience (time-to-kill windows, session pacing, win-rate bands, archetype earn rates) before editing constants.
- Verifying that balance config tables are decoupled from gameplay and UI logic so every tuning pass can be diffed, simulated, and gated in CI/CD.
- Interpreting Monte Carlo distributions (median vs mean, P10/P90 spread, outlier seeds) to flag power creep, progression cliffs, dominant strategies, or inflation.
- **Sibling Routing**:
  - Currency architecture, dual-currency sinks, and F2P monetization / ethics audits: `game-economy-designer`
  - Building a deterministic headless simulator, paired-seed policy runner, and JSONL summary pipeline: `headless-game-balance`
  - Modeling economies/mechanics in YAML with static analysis, ghost edges, and an MCP server: `mechflow`
  - Research-grade evolutionary generation and edge-weight balancing of economy graphs in Python: `geevo-game-economies`
  - Visual web stock-flow diagramming and hosted Monte Carlo Forecasts: `machinations-game-economy`
  - Qualitative MDA / player-motivation / falsifiable design hypothesis packets: `game-design-theory` and `experience-engine`
  - Runtime frame-drop profiling, demo feedback triage, and engine CI build pipelines: `game-perf`, `game-demo-feedback-triage`, and `game-ci-cd-pipeline`
  - External/local playtest and telemetry workflows (when installed): `test-playable-web-games`, `instrument-game-telemetry`, and `design-game-encounters`

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/Skill2Env` to compare the 7 pinned upstream file digests in `references/source.json`.

2. **Start from target player experience and inventory all systems**:
   - Write down the concrete player-experience targets first (session length, time-to-kill band, target clear/win rate, milestone timing for casual, average, and hardcore archetypes) and derive formulas backward from those targets rather than nudging isolated numbers.
   - Catalog every currency, faucet, hard sink (permanently removes currency), soft sink (recycles or shifts velocity), progression track, difficulty knob, and reward schedule.

3. **Separate formula tables from business logic**:
   - Verify that rates, costs, drop tables, HP/damage curves, and reward weights live in data/config files decoupled from gameplay code and UI presentation so candidates can be cloned, overridden, versioned, and reviewed in pull requests.
   - Flag hard-coded magic numbers or duplicated math between client UI and server/core simulation.

4. **Check curve shape, relative power, and boundary behavior**:
   - Evaluate every weapon, unit, card, or upgrade relative to enemy pools, resource scarcity, and alternatives; flag any strictly dominant option with no situational downside.
   - Inspect marginal progression ratios across tiers to detect dead zones, grind walls, progression cliffs, and compounding power creep.
   - Distinguish scaling approaches (stat multipliers only vs encounter composition changes vs AI behavioral upgrades) and verify reward pacing mixes predictable milestones with bounded variance.

5. **Validate with seeded Monte Carlo simulations and CI gates**:
   - Use seeded runs across fixed player archetypes and compare **median**, **mean**, **P10**, and **P90** (mean-median divergence exposes heavy skew or rare runaway paths).
   - Pair balance validation with parameter sweeps and boundary assertions in CI/CD (no negative pools, no zero-cost infinite loops, no runaway inflation, no impossible stages) — hand off simulator implementation to `headless-game-balance` or `mechflow`.

6. **Emit a prioritized balance report**:
   - Document version, analyzed targets, faucet/sink flow summary, archetype milestone table, identified imbalances ranked by severity, simulation evidence, and one-change-at-a-time tuning recommendations with expected second-order dynamics.

7. **Verify dual license attribution before copying upstream**:
   - Preserve both the `AlterLab_GameForge` `MIT` license file (`SkillHub/licenses/AlterLab-IEU/AlterLab_GameForge/97268169893f/LICENSE`) and `NVlabs/Skill2Env`'s `Apache-2.0` `LICENSE` plus `THIRD_PARTY_NOTICES.md` if redistributing upstream content.

## Examples

- **Verify a local `NVlabs/Skill2Env` clone against pinned SHA-256 digests**:
  ```bash
  python3 scripts/preflight.py --repo /abs/path/to/Skill2Env --json
  ```
- **Sparse-inspect only the skill and license records without downloading all 2,396 SkillHub skills**:
  ```bash
  git clone --filter=blob:none --no-checkout --sparse https://github.com/NVlabs/Skill2Env.git
  git -C Skill2Env checkout 8cef4aeeb1e859a9ea9b8963e13af981672724fe
  git -C Skill2Env sparse-checkout set SkillHub/skills/game-balance-check SkillHub/licenses/AlterLab-IEU/AlterLab_GameForge
  ```

## Best practices

- Never balance a stat in isolation; evaluate TTK, economy throughput, and competing choices together.
- Separate hard sinks (inflation control) from soft sinks (velocity control) before diagnosing hoarding.
- Treat averages as misleading until checked against P10/median/P90 quantiles from seeded runs.
- Keep `game-balance-check` focused on balance validation reports; route currency/monetization architecture to `game-economy-designer` and executable simulator harnesses to `headless-game-balance`.
- Re-check `SkillHub/skillhub_source_licenses.csv` and `THIRD_PARTY_NOTICES.md` whenever advancing the upstream commit pin.

## References

- [references/upstream.md](references/upstream.md) — pinned commit metadata, AlterLab MIT + Skill2Env Apache-2.0 provenance, security audit notes, and sibling routing.
- [references/source.json](references/source.json) — verified SHA-256 digests and GitHub blob URLs for 7 audited upstream files.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — authored routing, formula-decoupling, Monte Carlo, and license-boundary eval scenarios.
