---
name: mechflow
description: >
  Operate Yalton/mechflow (MIT, v0.1.0, Node >=22 + pnpm 9), an open-source Machinations-inspired
  systems modelling tool, local web editor, and stdio MCP server for YAML game economies and
  interacting mechanic maps. Use when running static analysis (feedback loops, bottlenecks,
  multipliers, infinite loops, coupling, interaction matrix, ghost edges), seeded Monte Carlo
  simulations (inflation, starvation, snowballing, cascades, variance), or automated balance
  stress tests (boundary sweeps, dominant combinations, obsolete subsystems, greedy exploit
  search, viable strategy space) via 16 MCP tools. Differentiate from machinations-game-economy
  (proprietary SaaS web platform), game-balance-check (audit reports), game-economy-designer
  (currency/monetization architecture), headless-game-balance (shipped-code simulator harness),
  and geevo-game-economies (evolutionary Python graph balancer). Triggers on: mechflow,
  mechflow-mcp, Yalton/mechflow, ghost edges, YAML game economy, Micro-Machinations MCP.
allowed-tools: Read Glob Grep Bash
compatibility: Node.js >=22 and pnpm 9 (or Docker Compose) for upstream builds; stdio MCP server and loopback-only local web server. Offline preflight runs in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/Yalton/mechflow
  upstream_commit: feea59b423ce6e79fef9b6643970eab4f6e2005b
  pinned_at: "2026-12-24"
---

# Mechflow (`Yalton/mechflow`)

Source-pinned operator guide for `Yalton/mechflow` (`MIT`, `v0.1.0`, commit `feea59b423ce6e79fef9b6643970eab4f6e2005b`, all 276 non-directory files audited). Mechflow is an independent open-source systems modelling workspace inspired by Machinations and Micro-Machinations (Joris Dormans) that runs both as a local web app and as a stdio MCP server over plain YAML model files. Zero upstream code is vendored into `jeo-skills`.

## When to use this skill

- Representing a game economy (pools, sources, drains, converters, gates, registers) and interacting mechanic maps (entities and mechanics reading/writing shared properties) in version-controlled YAML decoupled from engine code.
- Running static analysis over a model to surface feedback loops, bottlenecks, multipliers, infinite loops, subsystem coupling, interaction matrices, and ghost edges (mechanics sharing properties without explicit interactions).
- Executing seeded simulations (up to `100,000` steps) and Monte Carlo checks for inflation, starvation, snowballing, cascading failure, variance, and streaks.
- Running automated balance CI/CD stress tests: `sweep_boundaries`, `find_dominant_combinations`, `compare_systems`, `optimize_player`, and `possibility_space`.
- **Sibling Routing**:
  - Proprietary web modeling, curated public community diagrams, or hosted `my.machinations.io/mcp`: `machinations-game-economy`
  - Running deterministic simulations against the actual shipped game codebase and JSONL logs: `headless-game-balance`
  - Holistic balance validation reports across TTK and progression curves: `game-balance-check`
  - Currency architecture, dual-currency design, and F2P monetization/ethics audits: `game-economy-designer`
  - Research-grade evolutionary Python graph generation and weight search: `geevo-game-economies`
  - Qualitative MDA theory and design hypotheses: `game-design-theory` and `experience-engine`

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/mechflow` to compare the 8 pinned upstream file digests recorded in `references/source.json`.

2. **Build locally from a pinned checkout (Node `>=22`, `pnpm` 9)**:
   ```bash
   git clone https://github.com/Yalton/mechflow.git
   git -C mechflow checkout feea59b423ce6e79fef9b6643970eab4f6e2005b
   pnpm --dir mechflow install --frozen-lockfile
   pnpm --dir mechflow -r build
   ```
   Run the web UI from the repository root (`node packages/server/dist/bin.js --models models`), because static assets are served from `packages/web/dist` relative to cwd.

3. **Respect local server, Docker, and MCP security boundaries**:
   - `mechflow-serve` has **no authentication** and defaults to `127.0.0.1:3000`. The upstream `Dockerfile` passes `--host 0.0.0.0` so container port forwarding works — always bind published Docker ports to `127.0.0.1` only.
   - `mechflow-mcp --models <dir>` enforces lexical `path.resolve` containment (`resolveWithin`) on every tool path; keep the `--models` directory free of untrusted symlinks escaping that root.
   - Formula expressions use a pure AST evaluator (`packages/core/src/formula/evaluate.ts`, no `eval` or `Function`) with an explicit caller-supplied RNG callback. Concurrent browser/MCP edits use SHA-1 `If-Match` / `compareAndSwapFileSync` conflict detection (HTTP `409` on stale saves).

4. **Author decoupled YAML models and analyze before tuning**:
   - Keep formulas and parameters in YAML under `--models`, separate from engine runtime code. Run `list_models`, `read_model`, `write_model`, or `patch_model` (schema-validated before atomic disk writes) and inspect `analyze_model`, `trace_effects`, `list_ghost_edges`, and `get_interaction_matrix`.
   - Use `mark_no_interaction` to silence intentional non-interactions idempotently or `add_interaction` to wire missing links explicitly.

5. **Run seeded simulations and stress-test search tools**:
   - Reverse-engineer target thresholds from player experience, then run `simulate` with explicit integer `seed` and `steps` (`<= 100,000`).
   - Run `sweep_boundaries` to expose edge-parameter failures absent at defaults, `find_dominant_combinations` for runaway synergies, `compare_systems` for obsolete subsystems, `optimize_player` for greedy lookahead exploit hunting, and `possibility_space` to measure viable strategy breadth and robustness.

6. **Promote validated invariants into game CI/CD**:
   - Export confirmed YAML invariants and boundary thresholds into your shipped engine's paired-seed harness (`headless-game-balance`) to verify production code matches the abstract model.

## Examples

- **Register `mechflow-mcp` (stdio) with Claude Code after building locally**:
  ```bash
  claude mcp add mechflow -- node /abs/path/to/mechflow/packages/mcp/dist/bin.js --models /abs/path/to/models
  ```
- **Verify a local `Yalton/mechflow` checkout against pinned digests**:
  ```bash
  python3 scripts/preflight.py --repo /abs/path/to/mechflow --json
  ```

## Best practices

- Treat Mechflow as a fast design-time systems laboratory and verify final numbers against shipped code via `headless-game-balance`.
- Always pass an explicit integer `seed` to `simulate` so regression traces stay reproducible in pull requests.
- Never expose unauthenticated `mechflow-serve` on a public interface or bind Docker ports to `0.0.0.0`.
- Keep tests pointing at immutable fixtures rather than user-edited `models/` directories (matching upstream `AGENTS.md` convention).
- Do not confuse `mechflow` (open-source MIT local app + MCP) with the proprietary `machinations.io` SaaS platform.

## References

- [references/upstream.md](references/upstream.md) — pinned commit metadata, MIT license, security audit of 276 files, 16-tool MCP inventory, and sibling routing.
- [references/source.json](references/source.json) — verified SHA-256 digests and GitHub blob URLs for 8 audited upstream files.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — authored routing, MCP setup, security-boundary, and simulation/search eval scenarios.
