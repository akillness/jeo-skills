# Upstream Provenance: `Niko1221/Strata`

- **Repository**: <https://github.com/Niko1221/Strata>
- **Pinned Commit**: `7db50583baa0cb355bcb156cd51651260c771546` (`2026-12-12`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Release installers: `install.sh` (Linux/Mac) and `install.ps1` (Windows) from the latest GitHub release, then `strata launch`
- Desktop app: `Strata-*-windows-x64-setup.exe`, `*.AppImage`, `*.dmg` (engine downloaded on first start on Windows/Linux)
- Agent guidance: `AGENTS.md`, `docs/AI_SETUP.md`, `docs/AI_REFERENCE.md`

## Key Architecture & Concepts

- **Three parts**: desktop app (Tauri + Node host), Terminal (`strata` CLI/Control), and the C++/CUDA/HIP/SYCL/Metal engine plus a Python server exposing OpenAI- and Anthropic-compatible APIs.
- **Hardware-matched packs**: model packs sized for 12/24/32 GiB cards or unified memory; every pack can start on a 6 GiB GPU or a 16 GiB Mac, faster with more memory.
- **Provider policy**: ISTA-DASLab, then Unsloth, then Gyro, then others; honor an explicit user choice.
- **Safety defaults**: local-only server, API key beyond localhost, signed release feed and checksums verified by the installer.
- **Boundaries**: route generic hardware-fit sweeps to `llmfit`, Ollama uncensored setups to `all-uncensored-ai`, and raw llama.cpp tuning to `llama-cpp`. Zero upstream binaries or code are vendored.
