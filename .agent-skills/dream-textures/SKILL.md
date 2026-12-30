---
name: dream-textures
description: >
  Operate carson-katri/dream-textures (0.4.1, GPL-3.0), a Blender add-on embedding local Stable
  Diffusion (diffusers 0.27.2, torch 2.3.1) for seamless texture generation, depth-based
  Project Dream Texture scene texturing, inpainting/outpainting, 4x upscaling, and Cycles
  render-pass restyling. Use when choosing platform release archives including Apple
  Silicon/macOS MPS (requirements/mac-mps-cpu.txt), handling macOS Gatekeeper quarantine on
  .python_dependencies, importing .ckpt/.safetensors checkpoints, or checking model-weight
  download size and separate third-party weight licenses. Do not use for procedural PBR node
  authoring (material-maker), CC0 Poly Haven asset browsing (polyhavenassets), or Blender MCP
  control (blender-mcp, rust-blender-mcp). Triggers on: dream-textures, carson-katri/dream-textures,
  Blender Stable Diffusion, Project Dream Texture, mac-mps-cpu.txt, Blender AI seamless texture.
allowed-tools: Read Glob Grep Bash
compatibility: Blender >=3.1.0, prebuilt platform release archives recommended (Apple Silicon MPS/CPU, CUDA cu118, DirectML, ROCm 6.1); several GB free disk for weights. Preflight runs offline in Python 3.10+.
license: GPL-3.0
metadata:
  version: "1.0.0"
  source: https://github.com/carson-katri/dream-textures
  upstream_commit: 5895fcb5cb20eab1885276145b4d6ecec3d5a191
  release_tag: "0.4.1"
  pinned_at: "2026-12-30"
---
# Dream Textures (`carson-katri/dream-textures`)

Source-pinned operator guide for [`carson-katri/dream-textures`](https://github.com/carson-katri/dream-textures) release `0.4.1` (commit `5895fcb5cb20eab1885276145b4d6ecec3d5a191`, `GPL-3.0` root `LICENSE`; `GPL-3.0-or-later` header in `__init__.py`). Brings local Stable Diffusion (`diffusers==0.27.2`, `torch==2.3.1`) into Blender (`>=3.1.0`, `Image Editor -> Sidebar -> Dream`). Zero upstream source files, binaries, wheels, or model weights are vendored in `jeo-skills`.

## When to use this skill

- Generate seamless tiling textures, concept art, or background imagery directly inside Blender with local Stable Diffusion.
- Texture 3D geometry via **Project Dream Texture** (depth-to-image), restyle Cycles animations via the render pass, inpaint/outpaint, or 4x upscale images.
- Set up Dream Textures on **Apple Silicon / macOS (MPS/CPU)**, CUDA, DirectML, or ROCm using the matching prebuilt release archive.
- Review Hugging Face model weight downloads, disk usage, gated-model token hygiene, and separate third-party weight licenses.
- **Sibling Routing**:
  - Procedural PBR material authoring with zero AI weights: `material-maker`
  - Free CC0 HDRIs, PBR textures, and 3D models via Asset Browser: `polyhavenassets`
  - Agentic Blender scene automation over MCP: `blender-mcp` / `rust-blender-mcp`

## Instructions

1. **Run offline preflight first**:
   ```bash
   python3 scripts/preflight.py --json
   ```
   Pass `--repo /abs/path/to/dream-textures` (on macOS use `/private/tmp`) to verify the 8 pinned SHA-256 digests in `references/source.json`. Tool discovery is offline and sets `runtime_verified: false`.

2. **Install the matching prebuilt platform archive (do not manually install dev deps)**:
   - Upstream `docs/SETUP.md` explicitly advises downloading the prebuilt release archive for your platform from GitHub Releases rather than running dependency installers manually (those tools are for development).
   - Platform dependency profiles (`requirements/`):
     - **Apple Silicon / macOS**: `requirements/mac-mps-cpu.txt` (default on `darwin`; PyTorch `2.3.1` MPS/CPU).
     - **Windows / Linux CUDA**: `requirements/win-linux-cuda.txt` (CUDA `cu118`, `torch==2.3.1`).
     - **Windows DirectML**: `requirements/win-dml.txt`.
     - **Linux ROCm**: `requirements/linux-rocm.txt` (ROCm `6.1`).
   - **macOS Gatekeeper caveat (`README.md`)**: after verifying the downloaded release archive, macOS may quarantine bundled PyTorch `.dylib`/`.so` files inside `.python_dependencies`. Only after verifying source integrity, the user can clear the quarantine attribute on their Blender add-on's `.python_dependencies` directory.

3. **Manage model weight downloads and license separation carefully**:
   - **Disk space**: expect **several GB** of free storage for the add-on dependencies plus each downloaded model checkpoint.
   - **Representative upstream models (`docs/SETUP.md`)**:
     - General 512x512: `stabilityai/stable-diffusion-2-1-base`
     - Depth projection / render pass: `stabilityai/stable-diffusion-2-depth`
     - Inpainting / outpainting: `stabilityai/stable-diffusion-2-inpainting`
     - Upscaling: `stabilityai/stable-diffusion-x4-upscaler`
   - **License caveat**: Dream Textures add-on code is `GPL-3.0`, whereas separately downloaded third-party model weights (Stability AI, CompVis, Hugging Face checkpoints) carry their **own separate model licenses** (for example RAIL/community terms) that must be reviewed independently before commercial use.
   - **Tokens / cloud keys**: gated/private Hugging Face models require a user Hugging Face Hub token in preferences; optional DreamStudio requires a paid API key. Never store or commit tokens in project files.

4. **Run core Blender workflows**:
   - **Seamless textures**: enable `Seamless` in the `Dream` sidebar panel (`Image Editor -> Sidebar -> Dream`).
   - **Project Dream Texture (`docs/TEXTURE_PROJECTION.md`)**: load a depth model, switch to Edit Mode, select target faces (use Local View `/` to isolate objects from the depth map; subdivide large flat faces to reduce warping), select `Depth` or `Depth and Color`, and project.
   - **Local checkpoints**: use *Import Checkpoint File* for `.ckpt`, `.safetensors`, or `.pth` files (`v1`, `v2 (512, epsilon)`, or `v2 (768, v_prediction)`) to convert to Diffusers format.

5. **Confirm before downloading weights or clearing macOS quarantine**:
   - Downloading multi-GB Hugging Face checkpoints, connecting DreamStudio, or stripping `com.apple.quarantine` attributes modifies local state or fetches third-party binaries/models and requires user confirmation.

## Examples

- **Inspect which requirements file Dream Textures selects by default**:
  - `darwin` -> `requirements/mac-mps-cpu.txt` (`diffusers==0.27.2`, `torch==2.3.1`, `controlnet-aux==0.0.7`, `opencolorio==2.3.2`)
  - other OS -> `requirements/win-linux-cuda.txt`
- **Verify a local checkout against the pinned manifest**:
  ```bash
  python3 scripts/preflight.py --repo /private/tmp/dream-textures --json
  ```

## Best practices

- Prefer prebuilt release archives from GitHub Releases over manual pip installs into Blender's Python.
- Subdivide large unbroken faces and isolate target objects with Local View (`/`) before running depth projection.
- Track model-weight source repo and license alongside generated texture deliverables.
- Use `polyhavenassets` or `material-maker` when deterministic, zero-weight `CC0`/procedural PBR textures are a better fit.

## References

- [references/upstream.md](references/upstream.md) — backend profiles, Blender compatibility, model-weight caveats, and sibling routing.
- [references/source.json](references/source.json) — pinned `0.4.1` commit `5895fcb5cb20eab1885276145b4d6ecec3d5a191`, `GPL-3.0`, and 8 verified SHA-256 digests.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file digest checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — 4 authored Apple Silicon, model-weight license, depth-projection, and sibling-routing eval scenarios.
