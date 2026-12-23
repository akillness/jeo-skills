# Upstream Provenance: `Yalton/mechflow`

- **Repository**: <https://github.com/Yalton/mechflow>
- **Branch**: `main`
- **Pinned Commit**: `feea59b423ce6e79fef9b6643970eab4f6e2005b` (`2026-12-14T03:31:44Z`)
- **Version**: `0.1.0` (Node `>=22`, `pnpm` 9)
- **Pinned At**: `2026-12-24`
- **Stars at Audit**: `13` (all 276 non-directory files scanned)
- **Verified License**: `MIT` (`Copyright (c) 2026 Dalton Bailey`)

## Security & Operational Notes

- Static scan of all 276 non-directory files returned 0 LeaderboardCoup IOCs, 0 hidden Unicode controls, 0 native binaries, 0 `eval`/`Function` calls, and 0 unpinned shell/`npx` installers.
- `packages/core` stays DOM/filesystem/network-free (YAML parse/serialize only) and evaluates formulas via a pure AST evaluator (`packages/core/src/formula/evaluate.ts`) with explicit RNG.
- `packages/server` (`mechflow-serve`) has **no authentication** and binds `127.0.0.1:3000` by default. Note that `Dockerfile` uses `--host 0.0.0.0` for container forwarding, so publish host ports strictly on `127.0.0.1`.
- `packages/mcp` (`mechflow-mcp`) communicates over stdio newline-delimited JSON and enforces lexical `path.resolve` containment (`resolveWithin`) under `--models <dir>`; avoid placing untrusted symlinks inside the models folder.
- Concurrent browser/MCP writes rely on SHA-1 `If-Match` / `compareAndSwapFileSync` atomic compare-and-swap (returning HTTP `409` on conflict).

## 16 Upstream MCP Tools (`docs/mcp.md`)

- **Model IO & Editing**: `list_models`, `read_model`, `write_model`, `patch_model`, `mark_no_interaction`, `add_interaction`
- **Static Analysis**: `analyze_model`, `trace_effects`, `list_ghost_edges`, `get_interaction_matrix`
- **Simulation**: `simulate` (explicit integer `seed`, `steps <= 100,000`)
- **Search & Stress Tests**: `sweep_boundaries`, `find_dominant_combinations`, `compare_systems`, `optimize_player`, `possibility_space`

## Sibling Routing

- Proprietary Machinations SaaS, public community models, or hosted `my.machinations.io/mcp` -> `machinations-game-economy`
- Shipped-code deterministic simulator & JSONL summarizer -> `headless-game-balance`
- Holistic balance validation reports -> `game-balance-check`
- Currency/monetization architecture -> `game-economy-designer`
- Evolutionary Python graph generation & weight balancing -> `geevo-game-economies`
