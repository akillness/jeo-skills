---
name: headless-game-balance
description: >
  Operate the nitzangames/headless-game-balance skill (MIT) to build deterministic, seeded
  headless game simulations with versioned player behavior policies, paired-seed comparisons,
  simulation contracts, and structured JSONL run summaries for CI/CD balance tuning. Use when
  exposing impossible stages, difficulty cliffs, dominant choices, excessive reward variance,
  power creep, or balance regressions by running the real game logic without rendering, audio,
  or wall-clock delays. Differentiate from game-balance-check (holistic balance audit reports),
  game-economy-designer (currency and monetization design), mechflow (YAML/MCP economy and
  mechanic graphs), geevo-game-economies (evolutionary graph search), machinations-game-economy
  (proprietary web stock-flow diagrams), and game-perf (frame-rate profiling). Triggers on:
  headless-game-balance, paired-seed simulation, headless balance CI, summarize_runs.py,
  deterministic game simulator, policy trace.
allowed-tools: Read Glob Grep Bash
compatibility: Stack-neutral simulation methodology plus Python 3 stdlib JSONL summarizer (upstream scripts/summarize_runs.py). Offline preflight runs in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/nitzangames/headless-game-balance
  upstream_commit: 0b0a759c5ad446d5d677da52721d2ce6203b503d
  pinned_at: "2026-12-24"
---

# Headless Game Balance (`nitzangames/headless-game-balance`)

Source-pinned operator guide for `nitzangames/headless-game-balance` (`MIT`, commit `0b0a759c5ad446d5d677da52721d2ce6203b503d`, entire 5-file repository audited). Zero upstream prose or code is vendored into `jeo-skills`; this package records the reproducible headless-simulation contract, CI/CD tuning workflow, and sibling routing boundaries.

## When to use this skill

- Designing a deterministic headless simulation harness around the shipped game logic (never a duplicate reimplementation) to tune difficulty, progression, drops, shops, encounters, and win rates.
- Defining explicit player behavior policies (random legal, greedy, competent heuristic, conservative economy, oracle/search upper bound) decoupled from rules and balance tables.
- Running paired-seed Monte Carlo benchmarks and parameter sweeps in CI/CD to catch progression cliffs, impossible seeds, power creep, and balance regressions.
- Summarizing newline-delimited JSON run logs (`seed`, `won`, `reached_stage`, optional `score`, `duration_seconds`, `failure_reason`) into win rates, means, medians, and P10/P90 quantiles via upstream `scripts/summarize_runs.py`.
- **Sibling Routing**:
  - Holistic balance reports across TTK, economy, difficulty tiers, and reward schedules: `game-balance-check`
  - Currency architecture, dual-currency sinks, and F2P monetization / ethics audits: `game-economy-designer`
  - YAML economy/mechanic graph modeling, static loop/ghost-edge checks, and MCP search: `mechflow`
  - Evolutionary Python graph generation and edge-weight balancing: `geevo-game-economies`
  - Proprietary web stock-flow diagrams and hosted Forecasts: `machinations-game-economy`
  - Qualitative MDA theory and playtest feedback triage: `game-design-theory`, `game-demo-feedback-triage`
  - Frame-drop profiling and engine build/release pipelines: `game-perf`, `game-ci-cd-pipeline`
  - External/local browser playtesting and live telemetry (when installed): `test-playable-web-games`, `instrument-game-telemetry`

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/headless-game-balance` to verify all 5 pinned upstream file digests in `references/source.json`.

2. **Decouple rules, balance tables, and presentation**:
   - Confirm the simulator invokes the real game-logic module with rendering, audio, haptics, analytics, and wall-clock waits swapped out — never measure a separate toy reimplementation.
   - Pass balance config as cloneable, immutable data tables separate from business logic, route all randomness through an explicit seeded RNG state, and advance time via deterministic steps or events.
   - Record the split explicitly beside the simulator (shared vs replaced modules, reproducibility invariants, and optional step-by-step policy trace fields).

3. **Freeze one falsifiable balance question and named policies**:
   - Reverse-engineer each assertion from the target player experience (for example, competent policy clears 30–45%, stage 9 is not a cliff, no shop item exceeds purchase-share ceiling).
   - Give every automated policy an explicit name and version and keep policy heuristics separate from core rules. Never silently alter policy logic between baseline and candidate balance runs.

4. **Execute paired-seed Monte Carlo comparisons**:
   - Maintain a small fixed smoke seed set for fast branch-gate CI and a larger fixed benchmark seed set for release tuning; add exploratory random seeds only after paired comparison passes.
   - Never reseed mid-run unless the shipped game does so. Print the exact seed, balance version, and policy version for every outlier, failure, or invariant violation.

5. **Emit structured JSONL records and summarize with upstream tooling**:
   - Emit one JSON object per run containing `balance_version`, `policy_version`, `seed`, `won` (bool), `reached_stage`, final score/resources, simulated duration, and `failure_reason`.
   - Summarize runs using upstream `scripts/summarize_runs.py <runs.jsonl>` (stdlib-only Python) to compare `win_rate`, `mean`, `median`, `p10`, `p90`, `max`, and `failure_reasons` across baseline vs candidate.

6. **Tune one coherent variable group at a time with CI assertions**:
   - Save baseline JSONL outputs, change one decoupled config table group, re-run identical policies and seeds, and gate pull requests on boundary assertions (no infinite loops, no impossible stages, bounded win-rate/quantile drift, zero RNG non-determinism).
   - When reproducibility breaks, halt tuning immediately and isolate global RNG calls, unordered iteration, wall-clock reads, platform float drift, or mutated shared config.

## Examples

- **Verify a local `nitzangames/headless-game-balance` checkout**:
  ```bash
  python3 scripts/preflight.py --repo /abs/path/to/headless-game-balance --json
  ```
- **Run upstream stdlib JSONL summarizer against saved simulation logs**:
  ```bash
  python3 /abs/path/to/headless-game-balance/scripts/summarize_runs.py runs.jsonl
  ```

## Best practices

- Keep full per-decision policy traces opt-in so large CI benchmark sweeps remain fast while failed seeds stay replayable.
- Report `p10`, `median`, and `p90` alongside `mean` so tail spikes and progression cliffs never hide behind averages.
- Pin executable revision, balance config version, policy version, and ordered seed list in every saved artifact.
- Stop tuning whenever identical inputs produce different traces; fix determinism before interpreting metrics.
- Use `mechflow` for graph-level exploit/boundary search before writing a full engine harness when systems are still in YAML/design stage.

## References

- [references/upstream.md](references/upstream.md) — pinned commit metadata, MIT license, full 5-file audit notes, and sibling routing.
- [references/source.json](references/source.json) — verified SHA-256 digests and GitHub blob URLs for all 5 upstream files.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — authored routing, simulation-contract, paired-seed, and JSONL summary eval scenarios.
