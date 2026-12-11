# Upstream Provenance: `51bodila/all-uncensored-ai`

- **Repository**: <https://github.com/51bodila/all-uncensored-ai>
- **Pinned Commit**: `0d7c7959d86e98bacabc4623c743ae481bc9a73b` (`2026-12-11`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Repository: `git clone https://github.com/51bodila/all-uncensored-ai.git`
- Desktop entrypoints: `uai.py` / `install.sh` (macOS/Linux) / `install.ps1` (Windows)
- Mobile setup guide: `PHONE.md` (iPhone & Android local GGUF workflows)

## Key Architecture & Concepts

- **Hardware-Matched Model Ranking**: Probes CPU/RAM/GPU capabilities and picks the highest-ranked uncensored build that fits locally.
- **Ollama Runtime Tuning**: Configures local Ollama execution offline without accounts or remote quotas.
- **Cross-Device Coverage**: Covers desktop (`install.sh` / `install.ps1`) and mobile (`PHONE.md`) paths.
- **Boundaries**: Route general hardware-fit sweeps to `llmfit`, ablation workflows to `heretic`, and direct `llama.cpp` builds to `llama-cpp`.
