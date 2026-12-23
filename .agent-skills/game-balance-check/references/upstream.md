# Upstream Provenance: `NVlabs/Skill2Env` (`SkillHub/skills/game-balance-check`)

- **Repository**: <https://github.com/NVlabs/Skill2Env>
- **Subpath**: `SkillHub/skills/game-balance-check/SKILL.md`
- **Branch**: `main`
- **Pinned Commit**: `8cef4aeeb1e859a9ea9b8963e13af981672724fe` (`2026-12-22T18:19:12Z`)
- **Pinned At**: `2026-12-24`
- **Stars at Audit**: `269`
- **Verified License**: `MIT AND Apache-2.0`
  - **Skill origin**: `SkillHub/skillhub_source_licenses.csv` attributes `game-balance-check` to `https://github.com/AlterLab-IEU/AlterLab_GameForge` under **`MIT`** (`SkillHub/licenses/AlterLab-IEU/AlterLab_GameForge/97268169893f/LICENSE`, `Copyright (c) 2026 Cem Ipek, AlterLab Creative Technologies Laboratory`).
  - **Host repository**: `NVlabs/Skill2Env` root `LICENSE` is **`Apache-2.0`** (`Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES`), alongside `THIRD_PARTY_NOTICES.md`.

## Security & Inspection Notes

- Inspected read-only via GitHub API on `2026-12-24`; zero upstream scripts executed.
- `SkillHub/skills/game-balance-check/SKILL.md` contains zero LeaderboardCoup IOCs, zero hidden Unicode tag/BiDi controls, zero binary payloads, zero URLs, and zero shell/installer commands.
- Zero upstream prose is vendored verbatim; `SKILL.md` distills the workflow and CI/CD balance methodology in original English.

## Key Upstream Concepts Covered

1. Controlled asymmetry over flat symmetry: inventory all currencies, faucets, hard/soft sinks, progression tracks, difficulty knobs, and reward schedules.
2. Archetype pacing tables (casual, average, hardcore) with milestone windows and relative power comparison.
3. Difficulty scaling tiers (stat-only vs encounter composition vs AI behavior) and TTK band alignment.
4. Seeded Monte Carlo guidance comparing median vs mean and quantile spread before approving tuning passes.
5. Structured balance report format linking design changes to expected second-order dynamics and prioritized next steps.

## Sibling Routing

- Currency architecture & monetization/ethics audits -> `game-economy-designer`
- Seeded headless simulator contracts & JSONL run summarization -> `headless-game-balance`
- YAML/MCP systems graph analysis, static checks, and search -> `mechflow`
- Evolutionary graph generation & edge-weight balancing -> `geevo-game-economies`
- Proprietary web stock-flow modeling & Forecast runs -> `machinations-game-economy`
- Qualitative MDA & falsifiable hypothesis packets -> `game-design-theory`, `experience-engine`
