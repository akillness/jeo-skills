---
name: strata
description: >
  Operate Niko1221/Strata, the MIT local LLM inference engine and desktop app/Terminal (`strata launch`, `strata connect`) that runs large MoE models such as Qwen3.8-Flash-Next and Qwen3.6-35B-A3B on consumer NVIDIA, AMD, Intel Arc and Apple Silicon hardware with an OpenAI- and Anthropic-compatible local server. Use when planning a Strata install, picking a model pack (ISTA-DASLab, Unsloth, Gyro) that fits RAM/VRAM, or wiring Claude Code, Codex CLI or OpenCode to a local Strata endpoint. Do not use for generic hardware-fit benchmarking (route to llmfit), Ollama-based uncensored model setup (route to all-uncensored-ai), or raw llama.cpp server tuning (route to llama-cpp). Triggers on: strata, strata launch, strata connect, Niko1221/Strata, local moe inference, qwen3.8-flash-next.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream targets Windows/Linux x86-64 and macOS 15+ Apple Silicon with NVIDIA, AMD, Intel Arc or Metal hardware.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/Niko1221/Strata
  upstream_commit: 7db50583baa0cb355bcb156cd51651260c771546
  pinned_at: "2026-12-12"
---
# Strata (`Niko1221/Strata`)

Source-pinned operator guide for `Niko1221/Strata` (`MIT`), providing verified install workflows, hardware and model-pack boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate Niko1221/Strata, the MIT local LLM inference engine and desktop app/Terminal (`strata launch`, `strata connect`) that runs large MoE models such as Qwen3.8-Flash-Next and Qwen3.6-35B-A3B on consumer NVIDIA, AMD, Intel Arc and Apple Silicon hardware with an OpenAI- and Anthropic-compatible local server. Use when planning a Strata install, picking a model pack (ISTA-DASLab, Unsloth, Gyro) that fits RAM/VRAM, or wiring Claude Code, Codex CLI or OpenCode to a local Strata endpoint. Do not use for generic hardware-fit benchmarking (route to llmfit), Ollama-based uncensored model setup (route to all-uncensored-ai), or raw llama.cpp server tuning (route to llama-cpp). Triggers on: strata, strata launch, strata connect, Niko1221/Strata, local moe inference, qwen3.8-flash-next.
- **Boundary**: Gate installer scripts, large model downloads and any network exposure with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Check OS, CPU architecture, GPU/driver, RAM/VRAM and free disk before choosing a model pack; unified memory on Apple Silicon is one pool**
3. **Prefer the user's explicit model/provider; otherwise follow the maintainer policy ISTA-DASLab, then Unsloth, then Gyro, using only a pack that fits the hardware**
4. **Install through the release path (`install.sh` / `install.ps1` then `strata launch`), never from a source checkout, and read the plan before any download**
5. **Keep the server local-only by default; require an API key beyond localhost and explain any `--no-api-key` use**
6. **Gate installer execution, multi-GB model/engine downloads, driver changes, network exposure, and `strata connect` client config edits with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
