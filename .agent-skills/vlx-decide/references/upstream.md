# Upstream Provenance: `om-ai-lab/VLX-Decide`

- **Repository**: <https://github.com/om-ai-lab/VLX-Decide>
- **Pinned Commit**: `4c1dfe98794f8bc91d0b7f3f506260cb1db863d6` (`2026-12-11`)
- **License**: `NOASSERTION`
- **Primary Interface**: `api`

## Installation & Setup Channels

- Repository: `git clone https://github.com/om-ai-lab/VLX-Decide.git`
- Runtime & HTTP server: `vlx_decide_runtime.py`, `vlx_decide_server.py`, `vlx_decide/`
- Reference artifacts: `omlab/VLX-Decide-1.0-2B` (Hugging Face), `arXiv:2612.11416`, custom `OmAI Model License v1.0`

## Key Architecture & Concepts

- **Mixture-of-Recursions (MoR) System One Model**: Provides low-latency multimodal decision-making across digital UI and physical/embodied tasks.
- **Runtime + Server Split**: Exposes `vlx_decide_runtime.py` and `vlx_decide_server.py` for agent loop integration.
- **Custom Model License (`OmAI Model License v1.0`)**: Must be reviewed prior to commercial or derivative deployment; zero upstream code/weights vendored.
- **Boundaries**: Route general OS GUI automation harnesses to `computer-use` / `agent-s` and static VLM captioning to `llava`.
