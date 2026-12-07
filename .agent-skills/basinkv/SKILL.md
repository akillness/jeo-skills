---
name: basinkv
description: >
  Operate zellige-ai/basinkv, a bounded-VRAM sparse KV-cache offloading engine (OasisKV / SphereIndex / WHT-INT4 / RAM+NVMe tiered prefix caches) for llama.cpp, SGLang, and vLLM V1. Use when serving 64K to 256K+ long-context LLMs under tight GPU VRAM budgets without retraining, configuring `OasisKVConnector` in vLLM V1, launching SGLang with `--enable-oasiskv`, or patching pinned `llama.cpp` builds with `--oasiskv`. Do not use for general model weight quantization (route to gguf-quantization or awq-quantization). Triggers on: basinkv, oasiskv, OasisKVConnector, sparse kv cache, bounded vram kv offload, nvme kv cache, sphereindex, wht_int4.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream supports Linux NVIDIA CUDA GPUs (llama.cpp, SGLang, vLLM V1) and macOS Apple Silicon Metal (llama.cpp).
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/zellige-ai/basinkv
  upstream_commit: f5262a7d978e392f50db947af8769dd1ac7e10c1
  pinned_at: "2026-12-06"
---
# BasinKV (`zellige-ai/basinkv`)

Source-pinned operator guide for `zellige-ai/basinkv` (Apache-2.0), providing verified setup workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate zellige-ai/basinkv, a bounded-VRAM sparse KV-cache offloading engine (OasisKV / SphereIndex / WHT-INT4 / RAM+NVMe tiered prefix caches) for llama.cpp, SGLang, and vLLM V1. Use when serving 64K to 256K+ long-context LLMs under tight GPU VRAM budgets without retraining, configuring `OasisKVConnector` in vLLM V1, launching SGLang with `--enable-oasiskv`, or patching pinned `llama.cpp` builds with `--oasiskv`. Do not use for general model weight quantization (route to gguf-quantization or awq-quantization). Triggers on: basinkv, oasiskv, OasisKVConnector, sparse kv cache, bounded vram kv offload, nvme kv cache, sphereindex, wht_int4.
- Boundary: Gate GPU server launches, pinned `llama.cpp` source patching/CMake compilation, large NVMe cache directory allocations (`/tmp/basinkv_cache`), and `pip install` mutations with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Match workload and hardware to the target engine: `llama.cpp` (local single/parallel slots, CUDA or Metal), SGLang (multi-user serving), or vLLM V1 (zero-fork tiered prefix cache)**
3. **Check model architecture compatibility in upstream `docs/SUPPORTED_MODELS.md` before tuning `resident_tokens`, `pcie_quant` (`int8` / `wht_int4`), and `cache_mode` (`ram` / `nvme` / `mixed`)**
4. **For vLLM V1, install `basinkv` and configure `--no-enable-prefix-caching --kv-transfer-config` with `"kv_connector": "OasisKVConnector"`**
5. **For `llama.cpp`, apply `integrations/llamacpp/apply_llamacpp_wiring.py` against pinned commit `15dd330d5` and run `make -C integrations/llamacpp host-check` before GPU compilation**
6. **Verify CPU tests (`pytest tests/ -q`) before launching long-context serving daemons**
7. **Gate package installs, CMake builds, NVMe disk allocations, and long-running inference servers with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
