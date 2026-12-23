---
name: game-economy-designer
description: >
  Operate the NVlabs/Skill2Env SkillHub game-economy-designer workflow (MIT AlterLab_GameForge
  origin in Apache-2.0 Skill2Env) for currency architecture, faucet/sink ledgers, dual-currency
  boundaries, F2P monetization, battle pass economics, inflation control, and ethical dark-pattern
  or regulatory triage audits. Use when planning currency flows, archetype wealth projections,
  Gini/hoarding audits, or server-configurable tuning valves. Differentiate from
  game-balance-check (combat/difficulty validation), headless-game-balance (paired-seed
  simulator), mechflow (YAML/MCP graph modeling), geevo-game-economies (evolutionary balancer),
  machinations-game-economy (proprietary web diagrams), and game-design-theory. Triggers on:
  game-economy-designer, currency design, sink/source balance, F2P economy, battle pass economics,
  inflation control, dark-pattern monetization audit.
allowed-tools: Read Glob Grep Bash
compatibility: Stack-neutral economy design and audit workflow; no upstream installer or runtime required. Offline preflight runs in Python 3.10+.
license: MIT AND Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/NVlabs/Skill2Env
  upstream_commit: 8cef4aeeb1e859a9ea9b8963e13af981672724fe
  upstream_subpath: SkillHub/skills/game-economy-designer
  pinned_at: "2026-12-24"
---

# Game Economy Designer (`NVlabs/Skill2Env` — `SkillHub/skills/game-economy-designer`)

Source-pinned operator guide for the `SkillHub/skills/game-economy-designer` subpath of `NVlabs/Skill2Env` (commit `8cef4aeeb1e859a9ea9b8963e13af981672724fe`). The upstream skill originates from `AlterLab-IEU/AlterLab_GameForge` (`MIT`, preserved under `SkillHub/licenses/AlterLab-IEU/AlterLab_GameForge/97268169893f/LICENSE`), while the hosting `NVlabs/Skill2Env` repository is `Apache-2.0`. Zero upstream markdown text is vendored into `jeo-skills`.

## When to use this skill

- Designing single-, dual-, or multi-currency architectures where each currency serves a distinct progression axis and clear earn/spend loop.
- Building faucet/sink ledgers, archetype wealth projections (casual, average, hardcore), and inflation / Gini inequality forecasts before coding economy logic.
- Defining server-configurable tuning valves (drop rates, shop prices, exchange ratios, event caps) decoupled from client code and gameplay business logic.
- Auditing F2P monetization, battle passes, loot boxes, or bundles for dark patterns, whale concentration, and market-specific compliance flags (not formal legal advice).
- **Sibling Routing**:
  - Combat TTK, difficulty scaling, dominant-strategy checks, and progression validation reports: `game-balance-check`
  - Seeded headless simulator contracts, policies, and JSONL summary pipelines: `headless-game-balance`
  - YAML economy/mechanic graphs with static analysis, boundary sweeps, and MCP tools: `mechflow`
  - Evolutionary graph generation and weight balancing in Python: `geevo-game-economies`
  - Interactive stock-flow web modeling and hosted Monte Carlo Forecasts: `machinations-game-economy`
  - Core-loop design theory and qualitative player-motivation hypotheses: `game-design-theory` and `experience-engine`
  - Post-launch playtest triage, performance profiling, and build CI: `game-demo-feedback-triage`, `game-perf`, and `game-ci-cd-pipeline`
  - External/local telemetry and playtest workflows (when installed): `instrument-game-telemetry` and `test-playable-web-games`

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/Skill2Env` to verify the 7 pinned upstream file digests recorded in `references/source.json`.

2. **Define currency roles and target economic experience**:
   - Assign every currency a single explicit purpose (soft operational, crafting material, progression gate, or hard premium) and reject redundant currencies that blur spending decisions.
   - Anchor earn rates, sink prices, and exchange ratios to target player experience windows (sessions to first meaningful purchase, maintenance load, endgame wealth stability) before writing formulas.

3. **Separate economy tables and tuning valves from code**:
   - Store all faucet rates, sink prices, loot weights, pity counters, and exchange rates in versioned data tables with explicit default, min, and max bounds.
   - Treat balance sheets as testable inputs for CI/CD boundary checks (zero-arbitrage loops, bounded net inflation, nonnegative balances, conversion-rate invariants).

4. **Model flows, inflation, and sink attractiveness**:
   - Map every source and drain in a flow ledger distinguishing hard sinks (permanent destruction) from soft sinks (redistribution/velocity) and aspirational goals from friction taxes.
   - Project net wealth across casual (`~30m/day`), average (`~1.5h/day`), and hardcore (`~4h/day`) archetypes over Month 1/3/6/12, tracking weekly inflation targets (`< 2%/week` steady-state), wealth concentration (Gini `< 0.4` target), and top-faucet concentration (`< 30%`).
   - Run automated sweeps or hand the flow graph to `mechflow`, `headless-game-balance`, or `machinations-game-economy` to expose runaway compounding or starvation under extreme player behavior.

5. **Run ethical monetization and compliance screening**:
   - Review paid flows against dark-pattern risks (obfuscated conversion rates, manipulative urgency, pay-to-win power gaps, undisclosed odds).
   - Flag regional regulatory checkpoints (paid loot-box bans, gambling classification, probability disclosures, minor protections, EU consumer transparency) for qualified legal counsel review — never present designer checklists as legal advice.

6. **Deliver the Economy Model or Monetization Audit packet**:
   - Output currency table, ASCII/structured flow diagram, archetype projections, inflation table, sink attractiveness audit, post-launch alert thresholds, and server-configurable tuning valve ranges.

7. **Preserve dual license attribution before copying upstream**:
   - Retain both the `AlterLab_GameForge` `MIT` license file and `NVlabs/Skill2Env` `Apache-2.0` `LICENSE` + `THIRD_PARTY_NOTICES.md` if redistributing upstream material.

## Examples

- **Verify a local `NVlabs/Skill2Env` checkout against the pinned SHA-256 digests**:
  ```bash
  python3 scripts/preflight.py --repo /abs/path/to/Skill2Env --json
  ```
- **Sparse-inspect only `game-economy-designer` and its preserved MIT license**:
  ```bash
  git clone --filter=blob:none --no-checkout --sparse https://github.com/NVlabs/Skill2Env.git
  git -C Skill2Env checkout 8cef4aeeb1e859a9ea9b8963e13af981672724fe
  git -C Skill2Env sparse-checkout set SkillHub/skills/game-economy-designer SkillHub/licenses/AlterLab-IEU/AlterLab_GameForge
  ```

## Best practices

- Make high-volume sinks feel aspirational and transformative rather than mandatory punitive taxes.
- Check for cross-currency arbitrage paths whenever two currencies can trade directly or indirectly.
- Keep live-ops tuning valves server-side and bounded by CI range tests so emergency adjustments cannot introduce infinite loops.
- Treat regulatory checklists as engineering/design triage flags and escalate jurisdiction-specific gambling or consumer-law questions to legal counsel.
- Pair qualitative economy models here with executable seeded simulations (`headless-game-balance`, `mechflow`) before launch.

## References

- [references/upstream.md](references/upstream.md) — pinned commit metadata, AlterLab MIT + Skill2Env Apache-2.0 provenance, audit notes, and sibling routing.
- [references/source.json](references/source.json) — verified SHA-256 digests and GitHub blob URLs for 7 audited upstream files.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — authored routing, sink/inflation, tuning-valve, and license/legal-boundary eval scenarios.
