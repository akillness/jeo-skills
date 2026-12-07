---
name: comfyui
description: >
  Operate Comfy-Org/ComfyUI, the modular node-graph local AI engine and workflow API for generating images, video, 3D models, and audio with diffusion models down to 4GB VRAM via asynchronous weight streaming. Use when installing official ComfyUI, managing portable workflow JSON graphs, automating headless generation via REST/WebSocket API (`/prompt`, `/history`, `/view`), or troubleshooting PyTorch/VRAM flags. Do not use unofficial zero-code mirror/impersonator repos (e.g., `PrivateInverter/ComfyUI`). Triggers on: comfyui, Comfy-Org ComfyUI, diffusion node graph, comfy workflow json, comfyui api, local image generation pipeline.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Official upstream (`Comfy-Org/ComfyUI`) runs Python 3.10+ with PyTorch (CUDA, ROCm, MPS, or CPU).
license: GPL-3.0
metadata:
  version: "1.0.0"
  source: https://github.com/Comfy-Org/ComfyUI
  upstream_commit: 237920dcce5b5c100e91789f9058c486ceeb60cc
  pinned_at: "2026-12-06"
---
# ComfyUI (`Comfy-Org/ComfyUI`)

Source-pinned operator guide for `Comfy-Org/ComfyUI` (GPL-3.0), providing verified setup workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate Comfy-Org/ComfyUI, the modular node-graph local AI engine and workflow API for generating images, video, 3D models, and audio with diffusion models down to 4GB VRAM via asynchronous weight streaming. Use when installing official ComfyUI, managing portable workflow JSON graphs, automating headless generation via REST/WebSocket API (`/prompt`, `/history`, `/view`), or troubleshooting PyTorch/VRAM flags. Do not use unofficial zero-code mirror/impersonator repos (e.g., `PrivateInverter/ComfyUI`). Triggers on: comfyui, Comfy-Org ComfyUI, diffusion node graph, comfy workflow json, comfyui api, local image generation pipeline.
- Boundary: Use ONLY official `Comfy-Org/ComfyUI` (`comfy.org`) sources; NEVER download installers from zero-code impersonator repos such as `PrivateInverter/ComfyUI`. Gate PyTorch/requirements installs, model weight downloads, custom node installations, and `python main.py` server launches with user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Verify official provenance (`Comfy-Org/ComfyUI` or `comfy.org/download`) and reject unofficial `.exe` impersonators**
3. **Create an isolated Python 3.10+ virtual environment, install the matching PyTorch backend (CUDA/ROCm/MPS), and run `pip install -r requirements.txt`**
4. **Launch the local server on demand with `python main.py` (keep bound to localhost unless explicitly tunneling)**
5. **Version-control exported workflow `.json` files (API format for headless runs) and inspect custom nodes before installing**
6. **Automate headless batches via `POST /prompt`, WebSocket status streams, and `/history` rather than scraping the UI**
7. **Gate Python environment installs, multi-GB model downloads, third-party custom nodes, and server startup with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
