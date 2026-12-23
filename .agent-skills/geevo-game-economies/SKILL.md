---
name: geevo-game-economies
description: >
  Operate FlorianRupp/GEEvo-game-economies (MIT, default branch master, IEEE CEC 2024 companion
  code, arXiv:2404.18574) for evolutionary generation and simulation-driven edge-weight balancing
  of graph-based game economies in Python. Use when exploring automated economy topology search,
  constrained node graphs (Source, Pool, FixedPool, Converter, RandomGate, Drain), or target-pool
  resource balancing with frozen edge weights and evolutionary algorithms. Flags verified research
  caveats: pickle.load() in Graph.load()/Graph2.load(), missing pyproject/requirements manifest,
  no positive feedback loops, recursive spammer triggering, and the np.random.randint(1) bug in
  balancer.py. Differentiate from mechflow (production-oriented YAML/MCP tool),
  machinations-game-economy (proprietary web platform), headless-game-balance (shipped-code
  simulator), game-balance-check, and game-economy-designer. Triggers on: geevo,
  geevo-game-economies, GEEvo, evolutionary game economy balancing, FlorianRupp/GEEvo-game-economies.
allowed-tools: Read Glob Grep Bash
compatibility: Python 3 with manual numpy, networkx, and matplotlib installation (no pyproject.toml/requirements.txt upstream). Offline preflight runs in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/FlorianRupp/GEEvo-game-economies
  upstream_branch: master
  upstream_commit: 89485fdfde4dbdffba5d228f6cc352bac7056cde
  pinned_at: "2026-12-24"
---

# GEEvo Game Economies (`FlorianRupp/GEEvo-game-economies`)

Source-pinned operator guide for `FlorianRupp/GEEvo-game-economies` (`MIT`, default branch **`master`**, commit `89485fdfde4dbdffba5d228f6cc352bac7056cde`, IEEE CEC 2024 paper companion `arXiv:2404.18574`; all 13 repository files including `demo.ipynb` audited). Zero upstream code is vendored into `jeo-skills`.

## When to use this skill

- Running research experiments that procedurally generate valid directed game-economy graphs via `EvolutionaryGraphGeneration` using node-count configs (`Source`, `Pool`, `FixedPool`, `Converter`, `RandomGate`, `Drain`).
- Searching edge weights and `RandomGate` probabilities via `Balancer` / `BalancerV2` so a target `Pool` reaches a specified resource quantity after `n_sim_steps` (with optional `frozen_weights`).
- Comparing simulation-driven evolutionary balancing against manual parameter sweeps or spreadsheet formulas when prototyping early economy topologies.
- **Sibling Routing**:
  - Active YAML/MCP economy & mechanic modelling, static ghost-edge checks, and exploit search: `mechflow`
  - Proprietary web stock-flow diagrams and hosted Forecasts: `machinations-game-economy`
  - Deterministic paired-seed simulation against actual shipped game logic: `headless-game-balance`
  - Holistic balance validation reports and currency/monetization architecture: `game-balance-check` and `game-economy-designer`
  - Qualitative MDA core-loop design hypotheses: `game-design-theory` and `experience-engine`

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/GEEvo-game-economies` to check all 7 pinned upstream file digests recorded in `references/source.json`.

2. **Checkout the pinned `master` commit and install dependencies manually**:
   ```bash
   git clone https://github.com/FlorianRupp/GEEvo-game-economies.git
   git -C GEEvo-game-economies checkout 89485fdfde4dbdffba5d228f6cc352bac7056cde
   ```
   Upstream ships **no** `pyproject.toml`, `setup.py`, or `requirements.txt` — create a dedicated virtualenv and install `numpy`, `networkx`, and `matplotlib` explicitly (plus Jupyter if inspecting `demo.ipynb`).

3. **Respect verified security and code-quality caveats before running**:
   - **`pickle.load()` hazard**: `Graph.load()` and `Graph2.load()` in `geevo/graph.py` deserialize files with Python `pickle.load()`. Never load untrusted `.pkl` artifacts; serialize graph configs and weight arrays as JSON instead when integrating with CI.
   - **No positive feedback loops**: Dynamic edge weights driven by current pool levels are unsupported upstream (cycles work statically, not reinforcing dynamic feedback).
   - **Spammer triggering model**: Nodes trigger recursively whenever enough resources exist; treat outputs as aggressive-player upper bounds unless you add custom policy triggers.
   - **`np.random.randint(1)` defect**: In `geevo/evolution/balancer.py`, `np.random.randint(1)` always returns `0`, making crossover/mutation direction one-sided (`-` in crossover, `+` in mutate) unless patched in your own research fork.
   - **Explicit seeding required**: Call both `random.seed(seed)` and `np.random.seed(seed)` before generation or balancing runs so experiments stay reproducible and decoupled from global ambient state.

4. **Define target experience metrics and decouple graph configs**:
   - Specify target pool resource count, time horizon (`n_sim_steps`), and `frozen_weights` (constants locked by design constraints) as external configuration dicts derived from target player pacing.
   - Remember some graph topologies have no mathematically reachable solution; bound generation counts and validate feasibility with fast Monte Carlo rollouts (`n_sim`) before scaling runtime (upstream warns large configs can run from seconds to over an hour).

5. **Hand off candidate weights to CI/CD verification**:
   - Export discovered weights as plain JSON tables (never `.pkl`) and validate them inside `mechflow` (for dynamic loops/exploitation) or `headless-game-balance` (against real game logic and player policies) to guard against progression cliffs, inflation, and infinite loops.

## Examples

- **Verify a local `FlorianRupp/GEEvo-game-economies` checkout on branch `master`**:
  ```bash
  python3 scripts/preflight.py --repo /abs/path/to/GEEvo-game-economies --json
  ```
- **Seed a minimal generation + simulation check in an isolated virtualenv (upstream API)**:
  ```python
  import random, numpy as np
  from geevo import nodes as n
  from geevo.evolution.generator import EvolutionaryGraphGeneration
  from geevo.graph import Graph

  random.seed(42)
  np.random.seed(42)
  conf = {n.Source: 3, n.RandomGate: 2, n.Pool: 4, n.Converter: 1}
  egg = EvolutionaryGraphGeneration(conf)
  egg.run()
  g = Graph(conf, egg.get_best())
  g.simulate(10)
  ```

## Best practices

- Always treat GEEvo as a `2024` research prototype (`last commit 2024-10-22`), not a live-service production optimizer.
- Avoid `Graph.save()`/`Graph.load()` pickle artifacts in shared repos or CI caches; export plain JSON edge lists and weights.
- Patch or document the `np.random.randint(1)` defect in any local research fork before publishing quantitative benchmarks.
- Re-validate every evolved economy with `headless-game-balance` or `mechflow` because recursive triggering and lack of positive feedback loops miss real player behavior.

## References

- [references/upstream.md](references/upstream.md) — pinned `master` commit metadata, MIT license, full 13-file audit, caveats, and sibling routing.
- [references/source.json](references/source.json) — verified SHA-256 digests and GitHub blob URLs for 7 audited upstream files.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — authored routing, pickle-safety, modeling-limit, and reproducibility eval scenarios.
