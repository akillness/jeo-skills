# Upstream Provenance: `MassLab-SII/WorldAAKit`

- **Repository**: <https://github.com/MassLab-SII/WorldAAKit>
- **Pinned Commit**: `10a3b5f45d8fcc955a9add8e0132e6e624a69048` (`2026-12-13`)
- **License**: `Apache-2.0`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Repository: `git clone https://github.com/MassLab-SII/WorldAAKit.git`
- Package & environments: `pyproject.toml`, `environments/`, `scripts/`, `examples/`, `tests/`
- Documentation & leaderboard: `docs/en/index.md`, `docs/en/catalog.md`, `https://worldaa.sii.sh.cn/`, `arXiv:2612.13258`

## Key Architecture & Concepts

- **Unified World-Model Matrix**: Benchmarks world models across 4 task categories (`T1–T4`), 8 capability dimensions (`C1–C8`), and 5 tracks.
- **Multimodal Coverage**: Covers visual understanding, video generation, interactive world response, and robotic control under one protocol.
- **Modular Repo Layout**: Separates datasets (`worldaakit_data/`), model adapters (`worldaakit_models/`), and simulator `environments/`.
- **Boundaries**: Route pure text-LLM evals to `evaluating-llms-harness` / `opencompass` and Cosmos Policy robotics evals to `evaluating-cosmos-policy`.
