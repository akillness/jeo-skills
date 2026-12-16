---
name: awesome-free-fable
description: >
  Operate RitOnchain/awesome-free-fable (MIT AND CC-BY-4.0), a local coding AI setup guide and helper scripts for running Qwen4-35B-A3B-Fable-5-Coding-Distilled-GGUF (Apache-2.0, 35B MoE / 3B active) with a shared engram/PLE table on llama.cpp (`llama-server`) and connecting VS Code (Cline, Roo Code), OpenCode, or OpenAI-compatible Python clients with no API key. Use when checking hardware fit (`scripts/check.py`), selecting GGUF quant and engram/PLE tiers, or configuring localhost `127.0.0.1:8091` (`qwen4-fable`). Do not use for general multi-engine local model fitting across Ollama/vLLM/MLX (route to llmfit or strata) or raw llama.cpp server flags outside this distill setup (route to llama-cpp). Triggers on: awesome-free-fable, qwen4-fable, fable-5 coding distilled, llama-server ple engram, local free fable coding ai.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream helper scripts target llama.cpp (`llama-server`) on macOS/Linux (`scripts/*.sh`) and Windows (`scripts/*.ps1`) with Python 3 for hardware inspection.
license: MIT AND CC-BY-4.0
metadata:
  version: "1.0.0"
  source: https://github.com/RitOnchain/awesome-free-fable
  upstream_commit: b1c029ba89d5d277a456d1db04ecbcc6a7a23bc8
  pinned_at: "2026-12-16"
---
# Awesome Free Fable (`RitOnchain/awesome-free-fable`)

Source-pinned operator guide for `RitOnchain/awesome-free-fable` (`MIT` scripts/configs/examples + `CC-BY-4.0` guide; Hugging Face model weights `Apache-2.0`), providing verified local setup workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate RitOnchain/awesome-free-fable (MIT AND CC-BY-4.0), a local coding AI setup guide and helper scripts for running Qwen4-35B-A3B-Fable-5-Coding-Distilled-GGUF (Apache-2.0, 35B MoE / 3B active) with a shared engram/PLE table on llama.cpp (`llama-server`) and connecting VS Code (Cline, Roo Code), OpenCode, or OpenAI-compatible Python clients with no API key. Use when checking hardware fit (`scripts/check.py`), selecting GGUF quant and engram/PLE tiers, or configuring localhost `127.0.0.1:8091` (`qwen4-fable`). Do not use for general multi-engine local model fitting across Ollama/vLLM/MLX (route to llmfit or strata) or raw llama.cpp server flags outside this distill setup (route to llama-cpp). Triggers on: awesome-free-fable, qwen4-fable, fable-5 coding distilled, llama-server ple engram, local free fable coding ai.
- **License & Boundary**: `MIT` (code in `scripts/`, `examples/`, `configs/`) AND `CC-BY-4.0` (guide/images); upstream model weights (`Qwen4-35B-A3B-Fable-5-Coding-Distilled-GGUF`, `Apache-2.0`) are an experimental community fine-tune on 400 Fable 5 coding traces (not Fable 5 and not an Anthropic product). Keep zero upstream scripts or weights vendored, bind `llama-server` to `127.0.0.1`, and gate multi-GB downloads, server launch, and IDE config edits with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Run the read-only hardware check (`python3 scripts/check.py`) in an upstream checkout to inspect GPU VRAM, RAM, and free disk space before selecting a GGUF quant (`IQ2_XXS` 13.7 GB to `Q8_0` 39.6 GB) and engram/PLE file (`q8`, `q5`, or `iq4`)**
3. **Verify `llama-server` (`llama.cpp`) is installed and confirm both the chosen model GGUF and matching PLE/engram file exist under `MODELS_DIR` (default `models`)**
4. **Launch locally bound to loopback only (`bash scripts/start.sh Q4_K_M q8`, serving `http://127.0.0.1:8091` with `--alias qwen4-fable` and `-ot per_layer_token_embd=CPU`) and wire VS Code (Cline/Roo Code), OpenCode, or OpenAI-compatible clients without exposing unauthenticated LAN ports**
5. **Note the experimental scope clearly (community fine-tune of `Qwen4-35B-A3B` with no formal public benchmarks yet) and avoid sending secrets to sponsor/third-party links in upstream README**
6. **Gate `git clone`, `scripts/download.sh` / `download.ps1` multi-GB Hugging Face weight pulls, `scripts/start.sh` server startup, and editor/OpenCode configuration writes with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
