# Upstream Provenance: `nitzangames/headless-game-balance`

- **Repository**: <https://github.com/nitzangames/headless-game-balance>
- **Branch**: `main`
- **Pinned Commit**: `0b0a759c5ad446d5d677da52721d2ce6203b503d` (`2026-08-18T17:35:51Z`)
- **Pinned At**: `2026-12-24`
- **Stars at Audit**: `1` (low-star repository — all 5 files audited completely)
- **Verified License**: `MIT` (`Copyright (c) 2026 Nitzan Wilnai`)

## Security & Inspection Notes

- All 5 repository files (`LICENSE`, `SKILL.md`, `agents/openai.yaml`, `references/simulation-contract.md`, `scripts/summarize_runs.py`) were inspected line-by-line via GitHub API on `2026-12-24` without execution.
- Zero LeaderboardCoup IOCs, zero hidden Unicode tag/BiDi characters, zero native binaries, zero network/subprocess calls, zero obfuscated loaders, and zero external dependencies.
- `scripts/summarize_runs.py` is pure Python stdlib and validates required JSONL fields (`seed`, `won`, `reached_stage`).
- Zero upstream prose or script code is vendored into `jeo-skills`.

## Key Upstream Concepts Covered

1. Shared simulation boundary calling shipped game logic (replacing only rendering, audio, delays, and human input).
2. Explicit reproducibility contract (revision + balance config version + policy version + seed -> identical action trace and final state).
3. Optional 6-field policy trace for debugging failed or outlier seeds without slowing bulk sweeps.
4. Paired-seed baseline vs candidate comparisons using named, versioned behavior policies.
5. Stdlib JSONL run summary reporting `runs`, `wins`, `losses`, `win_rate`, `reached_stage` (`mean`, `median`, `p10`, `p90`, `max`), `failure_reasons`, and optional `score`/`duration_seconds`.

## Sibling Routing

- Holistic balance validation reports -> `game-balance-check`
- Currency architecture & monetization audits -> `game-economy-designer`
- YAML/MCP systems graph modeling & exploit search -> `mechflow`
- Evolutionary graph generation & balancing -> `geevo-game-economies`
- Proprietary web stock-flow diagramming -> `machinations-game-economy`
- Qualitative MDA & playtest triage -> `game-design-theory`, `game-demo-feedback-triage`
