# Upstream Provenance: `zellige-ai/basinkv`

- **Repository**: <https://github.com/zellige-ai/basinkv>
- **Pinned Commit**: `f5262a7d978e392f50db947af8769dd1ac7e10c1` (`2026-12-06`)
- **License**: `Apache-2.0`
- **Primary Interface**: `library`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/zellige-ai/basinkv.git`
- Python package (vLLM V1 / SGLang plugin): `pip install basinkv` or `pip install -e ".[dev]"`
- llama.cpp integration: patch pinned llama.cpp commit `15dd330d5` via `python3 integrations/llamacpp/apply_llamacpp_wiring.py <dir>` and build with CMake (CUDA or Metal)
- Supported runtimes/tools: python3, pip, cmake

## Key Architecture & Concepts

- **Bounded GPU Working Set + PCIe Lookahead**: Caps each full-attention head at a static GPU window (default `W = 2,048` tokens), keeping stock FlashAttention/FlashInfer decode kernels and CUDA graphs intact.
- **Tiered Host RAM & NVMe Offloading**: Stores evicted KV blocks in pinned host RAM or NVMe with INT8 or WHT-INT4 PCIe transfer quantization and 1-hop successor co-fetch.
- **Three-Engine Support (`oasiskv` namespace)**: Provides `OasisKVConnector` for zero-fork vLLM V1 prefix caching, `--enable-oasiskv --attention-backend oasiskv` for SGLang, and `--oasiskv` flags for patched `llama.cpp`.
- **Offline Verification**: Supports CPU pytest suite (`pytest tests/ -q`) and C++17 header check (`make -C integrations/llamacpp host-check`) without requiring `nvcc`.
- **Safe Operation**: Verified offline preflight validation (`scripts/preflight.py --json`) with SHA-256 file integrity digests; no upstream code is vendored.
- **Boundaries**: Gate GPU server launches, pinned `llama.cpp` source patching/CMake compilation, large NVMe cache directory allocations (`/tmp/basinkv_cache`), and `pip install` mutations with explicit user confirmation.
