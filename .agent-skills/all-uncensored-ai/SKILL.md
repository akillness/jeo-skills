---
name: all-uncensored-ai
description: >
  Operate 51bodila/all-uncensored-ai, the MIT local uncensored model selector and Ollama tuner that inspects hardware fit across Windows, macOS, Linux, and phones (PHONE.md), ranks models, and configures local offline inference. Use when matching device hardware to uncensored GGUF/Ollama models or inspecting uai.py and PHONE.md workflows. Do not use for general hardware RAM/VRAM benchmarking across standard models (route to llmfit), directional refusal ablation on weights (route to heretic), or direct llama.cpp server flags (route to llama-cpp). Triggers on: all-uncensored-ai, uai.py, uncensored ollama, local uncensored ai, phone local llm.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream targets macOS/Linux/Windows with Python + Ollama and phone guides via Termux/local GGUF.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/51bodila/all-uncensored-ai
  upstream_commit: 0d7c7959d86e98bacabc4623c743ae481bc9a73b
  pinned_at: "2026-12-11"
---
# All Uncensored AI (`51bodila/all-uncensored-ai`)

Source-pinned operator guide for `51bodila/all-uncensored-ai` (`MIT`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate 51bodila/all-uncensored-ai, the MIT local uncensored model selector and Ollama tuner that inspects hardware fit across Windows, macOS, Linux, and phones (PHONE.md), ranks models, and configures local offline inference. Use when matching device hardware to uncensored GGUF/Ollama models or inspecting uai.py and PHONE.md workflows. Do not use for general hardware RAM/VRAM benchmarking across standard models (route to llmfit), directional refusal ablation on weights (route to heretic), or direct llama.cpp server flags (route to llama-cpp). Triggers on: all-uncensored-ai, uai.py, uncensored ollama, local uncensored ai, phone local llm.
- **Boundary**: Gate `install.sh` / `install.ps1`, Ollama installation, and multi-GB model pulls with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Inspect hardware specs, Python, and Ollama availability (`ollama --version`, RAM/VRAM) before pulling models**
3. **Review `uai.py`, `uai/`, and `PHONE.md` (or `AGENTS.md`) for desktop vs mobile model selection and quantization sizing**
4. **Compare ranked model recommendations against available RAM/VRAM before running any installer or `ollama pull`**
5. **Keep inference offline/local and verify custom Ollama Modelfile/system-prompt settings before committing config edits**
6. **Gate `install.sh` / `install.ps1`, Ollama daemon installs, and multi-GB model downloads with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
