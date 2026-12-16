# Upstream Provenance: `RitOnchain/awesome-free-fable`

- **Repository**: <https://github.com/RitOnchain/awesome-free-fable>
- **Pinned Commit**: `b1c029ba89d5d277a456d1db04ecbcc6a7a23bc8` (`2026-12-16`)
- **License**: `MIT AND CC-BY-4.0` (`scripts/`, `examples/`, `configs/` under MIT; written guide/images under CC-BY-4.0; upstream Hugging Face weights `Qwen4-35B-A3B-Fable-5-Coding-Distilled-GGUF` under Apache-2.0)
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Repository: `git clone https://github.com/RitOnchain/awesome-free-fable.git`
- Hardware check (read-only): `python3 scripts/check.py`
- On-demand weight download (user-gated): `bash scripts/download.sh Q4_K_M q8` (or `.\scripts\download.ps1` on Windows)
- Local OpenAI-compatible server: `bash scripts/start.sh Q4_K_M q8` (`http://127.0.0.1:8091`, alias `qwen4-fable`)

## Key Architecture & Concepts

- **35B MoE / 3B Active Distill**: Community fine-tune of `Qwen4-35B-A3B` trained on 400 curated Fable 5 coding and debugging trajectories, paired with a shared PLE/engram table (`q8`, `q5`, `iq4`) offloaded via `-ot per_layer_token_embd=CPU`.
- **Quantization Ladder**: 7 GGUF sizes ranging from 13.7 GB (`IQ2_XXS`) to 39.6 GB (`Q8_0`), using `llama-server` with `--jinja` and `q8_0` KV cache (`CTX=65536` default).
- **License & Safety Boundary**: Keep zero upstream scripts, guides, or multi-GB GGUF weights vendored in `jeo-skills`; bind to `127.0.0.1` only and gate downloads, server startup, and IDE/OpenCode config writes with user confirmation.
- **Boundaries**: Route multi-engine local LLM sizing/serving to `llmfit` or `strata`, and generic `llama.cpp` server tuning to `llama-cpp`.
