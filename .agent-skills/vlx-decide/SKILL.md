---
name: vlx-decide
description: >
  Operate om-ai-lab/VLX-Decide, a System One multimodal decision model powered by Mixture-of-Recursions (MoR) for fast decisions across digital GUI and physical embodied environments via `vlx_decide_runtime.py` and `vlx_decide_server.py`. Use when inspecting VLX-Decide inference server setup, runtime contracts, MoR recursion settings, or `omlab/VLX-Decide-1.0-2B` deployment boundaries. Observe custom OmAI Model License v1.0 terms; do not use for general OS GUI automation workflows (route to computer-use or agent-s) or static vision captioning (route to llava). Triggers on: vlx-decide, vlx_decide_server, mixture of recursions, system one multimodal agent, omlab.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream uses Python, PyTorch/Transformers/vLLM dependencies, and OmAI Model License v1.0.
license: NOASSERTION
metadata:
  version: "1.0.0"
  source: https://github.com/om-ai-lab/VLX-Decide
  upstream_commit: 4c1dfe98794f8bc91d0b7f3f506260cb1db863d6
  pinned_at: "2026-12-11"
---
# VLX-Decide (`om-ai-lab/VLX-Decide`)

Source-pinned operator guide for `om-ai-lab/VLX-Decide` (`NOASSERTION`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate om-ai-lab/VLX-Decide, a System One multimodal decision model powered by Mixture-of-Recursions (MoR) for fast decisions across digital GUI and physical embodied environments via `vlx_decide_runtime.py` and `vlx_decide_server.py`. Use when inspecting VLX-Decide inference server setup, runtime contracts, MoR recursion settings, or `omlab/VLX-Decide-1.0-2B` deployment boundaries. Observe custom OmAI Model License v1.0 terms; do not use for general OS GUI automation workflows (route to computer-use or agent-s) or static vision captioning (route to llava). Triggers on: vlx-decide, vlx_decide_server, mixture of recursions, system one multimodal agent, omlab.
- **License & Boundary**: Subject to `OmAI Model License v1.0` (`LICENSE`); gate pip/GPU installs, multi-GB Hugging Face weight downloads (`VLX-Decide-1.0-2B`), and `vlx_decide_server.py` port binding with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Review `LICENSE` (`OmAI Model License v1.0`), `README.md`, and `requirements.txt` for usage restrictions and CUDA/GPU requirements**
3. **Inspect `vlx_decide_runtime.py`, `vlx_decide_server.py`, and `vlx_decide/` module APIs before starting inference servers**
4. **Distinguish System One fast decision serving (`vlx_decide_server.py`) from full OS action harnesses (`computer-use` / `agent-s`)**
5. **Check local port bindings and GPU VRAM budget before launching `vlx_decide_server.py` or pulling weights**
6. **Gate `pip install`, Hugging Face model downloads, and server startup/port binding with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
