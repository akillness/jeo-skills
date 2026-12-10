---
name: ace-step
description: >
  Operate ACE-Music/ACE-Step-1.5, an MIT open-source local music generation model supporting 1000+ styles, 50+ languages, BPM/key/scale control, stem separation, Vocal2BGM, and LoRA training while running 2B turbo under <=4-6 GB VRAM with INT8/CPU offload (or 4B XL models on >=12-20 GB VRAM) across CUDA, Apple MPS, ROCm, Intel XPU, and CPU. Use when installing via uv sync, choosing a VRAM-appropriate model tier, launching uv run acestep (Gradio) or acestep-api, or generating seamless game music and loops. Do not use for retro chiptune SFX (route to rfxgen) or TTS voiceovers (route to elevenlabs-tts). Triggers on: ace-step, ACE-Step-1.5, local game music generation, uv run acestep, acestep-api.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream requires Python 3.11-3.12 (3.12 on Windows ROCm), uv, and CUDA/MPS/ROCm/XPU/CPU.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/ACE-Music/ACE-Step-1.5
  upstream_commit: ca1e85fe9430179831e6bc6be790c332190a3866
  pinned_at: "2026-12-10"
---
# ACE-Step 1.5 (`ACE-Music/ACE-Step-1.5`)

Source-pinned operator guide for `ACE-Music/ACE-Step-1.5` (MIT), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate ACE-Music/ACE-Step-1.5, an MIT open-source local music generation model supporting 1000+ styles, 50+ languages, BPM/key/scale control, stem separation, Vocal2BGM, and LoRA training while running 2B turbo under <=4-6 GB VRAM with INT8/CPU offload (or 4B XL models on >=12-20 GB VRAM) across CUDA, Apple MPS, ROCm, Intel XPU, and CPU. Use when installing via uv sync, choosing a VRAM-appropriate model tier, launching uv run acestep (Gradio) or acestep-api, or generating seamless game music and loops. Do not use for retro chiptune SFX (route to rfxgen) or TTS voiceovers (route to elevenlabs-tts). Triggers on: ace-step, ACE-Step-1.5, local game music generation, uv run acestep, acestep-api.
- Boundary: Gate uv sync installs, multi-GB Hugging Face/ModelScope weight downloads, Gradio/API server launches, and LoRA training runs with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Check `uv`, Python 3.11-3.12 (`3.12` for Windows ROCm), and available GPU/MPS VRAM before cloning `ACE-Music/ACE-Step-1.5`**
3. **Select a VRAM-safe model tier: `2B turbo` + INT8/CPU offload for `<=6 GB` VRAM (or `acestep-5Hz-lm-0.6B` for 6-8 GB), `1.7B` for 8-16 GB, and `xl-turbo`/`xl-sft` (4B DiT) for `>=12-20 GB` VRAM**
4. **Install dependencies (`uv sync`) and launch either Gradio (`uv run acestep` on `:7860`) or REST API (`uv run acestep-api` on `:8001`) on demand**
5. **Use BPM, key/scale, time signature, reference audio, repaint, or stem separation controls when producing game background tracks and loops**
6. **Gate `uv sync`, multi-GB checkpoint downloads, server launches (`:7860`/`:8001`), and Gradio LoRA training with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
