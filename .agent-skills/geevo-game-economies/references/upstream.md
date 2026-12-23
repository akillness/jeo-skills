# Upstream Provenance: `FlorianRupp/GEEvo-game-economies`

- **Repository**: <https://github.com/FlorianRupp/GEEvo-game-economies>
- **Default Branch**: `master`
- **Pinned Commit**: `89485fdfde4dbdffba5d228f6cc352bac7056cde` (`2024-10-22T17:51:47Z`)
- **Pinned At**: `2026-12-24`
- **Stars at Audit**: `6` (low-star repository — all 13 files audited completely)
- **Verified License**: `MIT` (`Copyright (c) 2024 Florian`)
- **Citation**: Florian Rupp & Kai Eckert, *GEEvo: Game Economy Generation and Balancing with Evolutionary Algorithms*, IEEE CEC 2024 (<http://arxiv.org/abs/2404.18574>).

## Security & Code-Quality Audit Notes

- All 13 repository files (`.gitignore`, `LICENSE`, `README.md`, `demo.ipynb`, `geevo/*.py`, `geevo/evolution/*.py`, `img/*.png`) were inspected on `2026-12-24` without execution.
- Zero LeaderboardCoup IOCs, zero hidden Unicode tag/BiDi characters, zero native binaries, zero network calls, zero subprocess/shell execution.
- **Safety caveat**: `Graph.load()` and `Graph2.load()` in `geevo/graph.py` invoke `pickle.load()`; never load untrusted `.pkl` files. Prefer JSON serialization for CI artifacts.
- **Packaging caveat**: No `pyproject.toml`, `setup.py`, or `requirements.txt` exists; install `numpy`, `networkx`, and `matplotlib` manually inside a dedicated virtualenv.
- **Modeling/bug caveats**:
  - Positive feedback loops (dynamic pool-dependent edge weights) are unsupported.
  - Nodes fire recursively whenever resources suffice (spammer play style only).
  - `np.random.randint(1)` in `geevo/evolution/balancer.py` always returns `0`, making crossover/mutation sign selection one-sided.
  - Explicit `random.seed()` and `np.random.seed()` calls are required for reproducibility.

## Sibling Routing

- Active YAML/MCP economy modeling, static analysis, and exploit search -> `mechflow`
- Proprietary web stock-flow diagrams and hosted Forecasts -> `machinations-game-economy`
- Shipped-code deterministic simulation & JSONL summaries -> `headless-game-balance`
- Holistic balance validation reports -> `game-balance-check`
- Currency architecture & monetization audits -> `game-economy-designer`
