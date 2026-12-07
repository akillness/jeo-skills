# Upstream Provenance: `Comfy-Org/ComfyUI`

- **Repository**: <https://github.com/Comfy-Org/ComfyUI>
- **Pinned Commit**: `237920dcce5b5c100e91789f9058c486ceeb60cc` (`2026-12-06`)
- **License**: `GPL-3.0`
- **Primary Interface**: `service`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/Comfy-Org/ComfyUI.git` (GPL-3.0, Python 3.10+)
- Official Desktop app: `https://www.comfy.org/download`
- Manual Python venv: `pip install -r requirements.txt && python main.py` (with appropriate PyTorch CUDA/ROCm/MPS wheel)
- Supported runtimes/tools: python3, pip

## Key Architecture & Concepts

- **Modular Node Graph & Portable Workflows**: Expresses checkpoint loading, conditioning, sampling, VAE decode, and saving as reproducible JSON workflow graphs.
- **Asynchronous Weight Streaming**: Runs large open-source diffusion models on consumer hardware down to 4GB VRAM + 8GB RAM without sacrificing GPU utilization.
- **Programmatic REST & WebSocket API**: Automates batch pipelines via `POST /prompt`, WebSocket progress events, `/history`, and `/view` endpoints.
- **Supply-Chain Provenance Guard**: Verified against official `Comfy-Org/ComfyUI` (GPL-3.0, 150K+ stars). Explicitly rejects fake Windows `.exe` mirror repos like `PrivateInverter/ComfyUI`.
- **Safe Operation**: Verified offline preflight validation (`scripts/preflight.py --json`) with SHA-256 file integrity digests; no upstream code is vendored.
- **Boundaries**: Use ONLY official `Comfy-Org/ComfyUI` (`comfy.org`) sources; NEVER download installers from zero-code impersonator repos such as `PrivateInverter/ComfyUI`. Gate PyTorch/requirements installs, model weight downloads, custom node installations, and `python main.py` server launches with user confirmation.
