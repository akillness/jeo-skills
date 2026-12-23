# Upstream Provenance: `NVlabs/Skill2Env` (`SkillHub/skills/game-economy-designer`)

- **Repository**: <https://github.com/NVlabs/Skill2Env>
- **Subpath**: `SkillHub/skills/game-economy-designer/SKILL.md`
- **Branch**: `main`
- **Pinned Commit**: `8cef4aeeb1e859a9ea9b8963e13af981672724fe` (`2026-12-22T18:19:12Z`)
- **Pinned At**: `2026-12-24`
- **Stars at Audit**: `269`
- **Verified License**: `MIT AND Apache-2.0`
  - **Skill origin**: `SkillHub/skillhub_source_licenses.csv` attributes `game-economy-designer` to `https://github.com/AlterLab-IEU/AlterLab_GameForge` under **`MIT`** (`SkillHub/licenses/AlterLab-IEU/AlterLab_GameForge/97268169893f/LICENSE`, `Copyright (c) 2026 Cem Ipek, AlterLab Creative Technologies Laboratory`).
  - **Host repository**: `NVlabs/Skill2Env` root `LICENSE` is **`Apache-2.0`** (`Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES`), alongside `THIRD_PARTY_NOTICES.md`.

## Security & Inspection Notes

- Inspected read-only via GitHub API on `2026-12-24`; zero upstream scripts executed.
- `SkillHub/skills/game-economy-designer/SKILL.md` contains zero LeaderboardCoup IOCs, zero hidden Unicode tag/BiDi controls, zero binary payloads, zero URLs, and zero shell/installer commands.
- Zero upstream prose is vendored verbatim; `SKILL.md` provides original operator guidance and references to pinned upstream blobs.

## Key Upstream Concepts Covered

1. Currency architecture assigning one clear progression axis per currency and auditing cross-currency exchange/arbitrage loops.
2. Archetype wealth projections (casual, average, hardcore), inflation bands (`< 2%/week` steady-state), Gini concentration (`< 0.4`), and top-faucet concentration (`< 30%`).
3. Sink attractiveness audits contrasting aspirational goals against mandatory maintenance taxes.
4. Server-configurable tuning valves (default/min/max bounds) decoupled from client gameplay code.
5. Ethical monetization / dark-pattern screening and regional compliance triage flags (always escalated to legal counsel).

## Sibling Routing

- Balance/TTK/difficulty validation reports -> `game-balance-check`
- Seeded headless simulation contracts & JSONL summarizer -> `headless-game-balance`
- YAML/MCP systems graph analysis & stress search -> `mechflow`
- Evolutionary graph generation & balancing -> `geevo-game-economies`
- Proprietary web modeling & Forecast runs -> `machinations-game-economy`
- Qualitative MDA & hypothesis validation -> `game-design-theory`, `experience-engine`
