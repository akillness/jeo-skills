# Upstream Provenance: `ACE-Music/ACE-Step-1.5`

- **Repository**: <https://github.com/ACE-Music/ACE-Step-1.5>
- **Pinned Commit**: `ca1e85fe9430179831e6bc6be790c332190a3866` (`2026-08-29`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Clone & sync: `git clone https://github.com/ACE-Music/ACE-Step-1.5.git && cd ACE-Step-1.5 && uv sync`
- Gradio studio UI (`:7860`): `uv run acestep`
- Local REST API (`:8001`): `uv run acestep-api`

## Key Architecture & Concepts

- **Hardware-Scalable DiT + LM Tiers**: Runs `2B turbo` under `<=6 GB` VRAM with INT8/offload up to `4B XL` DiT + `4B` LM on `>=24 GB` across CUDA, Apple Silicon MPS, ROCm, and CPU.
- **Game Audio Controls**: Supports 1000+ styles, BPM/key/time-signature locking, reference-guided covers, selective repainting, stem separation, and 1-hour Gradio LoRA fine-tuning.
- **Boundaries**: Route procedural 8-bit SFX to `rfxgen` and voice synthesis to `elevenlabs-tts`; gate `uv sync`, weight downloads, servers, and training with user confirmation.
