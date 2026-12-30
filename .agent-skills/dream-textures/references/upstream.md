# Upstream Provenance: `carson-katri/dream-textures`

- **Repository**: <https://github.com/carson-katri/dream-textures>
- **Branch**: `main`
- **Pinned Commit**: `5895fcb5cb20eab1885276145b4d6ecec3d5a191` (`2026-09-17T11:34:23Z`)
- **Latest Release Tag**: `0.4.1` (`version.py`: `(0, 4, 1)`, `bl_info`: Blender `>=3.1.0`)
- **Pinned At**: `2026-12-30`
- **Verified License**: `GPL-3.0` (`LICENSE`; `__init__.py` carries GPLv3 "or any later version" header)

## Platform Dependency Profiles (`requirements/`)

- `requirements/mac-mps-cpu.txt` (default on `darwin`): `diffusers==0.27.2`, `torch==2.3.1`, `controlnet-aux==0.0.7`, `opencolorio==2.3.2`, `transformers`, `accelerate`, `huggingface_hub>=0.19.3`, `invisible-watermark`, `pytorch-lightning`, `tensorboard`, `omegaconf`, `scipy`, `matplotlib`.
- `requirements/win-linux-cuda.txt` (CUDA `cu118`).
- `requirements/win-dml.txt` (DirectML).
- `requirements/linux-rocm.txt` (ROCm `6.1`).

## Setup & Model Caveats

- Upstream `docs/SETUP.md` warns not to manually run dev dependency installers — use prebuilt GitHub Release archives matching your OS/GPU backend.
- macOS Gatekeeper may quarantine bundled PyTorch `.dylib`/`.so` files inside `.python_dependencies`; clear `com.apple.quarantine` only after verifying release archive provenance.
- Model weights consume several GB each and are downloaded separately from Hugging Face (or imported from local `.ckpt`/`.safetensors`/`.pth` files).
- Gated Hugging Face models require a user HF Hub token; optional DreamStudio requires a paid API key.
- Separately downloaded model weights carry their own third-party licenses distinct from Dream Textures' `GPL-3.0` add-on code.

## Security Audit Notes

- Read-only inspection via GitHub API at pinned commit `5895fcb5cb20eab1885276145b4d6ecec3d5a191`.
- Zero upstream source code, wheels, binaries, or model weights vendored into `jeo-skills`; zero remote pipe-to-shell installers documented.

## Sibling Routing

- Procedural PBR materials without AI weights -> `material-maker`
- CC0 Poly Haven HDRIs/textures/models -> `polyhavenassets`
- Blender MCP automation -> `blender-mcp` / `rust-blender-mcp`
