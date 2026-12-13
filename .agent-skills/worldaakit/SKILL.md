---
name: worldaakit
description: >
  Operate MassLab-SII/WorldAAKit, the Apache-2.0 unified evaluation toolkit implementing WorldAA (arXiv:2612.13258) for world models across 4 task categories (T1-T4), 8 capability dimensions (C1-C8), and 5 model tracks spanning visual understanding, video generation, interactive world response, and robotic control. Use when inspecting WorldAAKit benchmark configs, tracks, or evaluation protocols. Do not use for text-LLM benchmarks (route to evaluating-llms-harness or opencompass) or NVIDIA Cosmos policy robotics evals (route to evaluating-cosmos-policy). Triggers on: worldaakit, worldaa, world model benchmark, arxiv 2612.13258, world modeling evaluation.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream is an Apache-2.0 Python package (`pyproject.toml`) evaluating world models across visual understanding, video generation, world response, and robotics.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/MassLab-SII/WorldAAKit
  upstream_commit: 10a3b5f45d8fcc955a9add8e0132e6e624a69048
  pinned_at: "2026-12-13"
---
# WorldAAKit (`MassLab-SII/WorldAAKit`)

Source-pinned operator guide for `MassLab-SII/WorldAAKit` (`Apache-2.0`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate MassLab-SII/WorldAAKit, the Apache-2.0 unified evaluation toolkit implementing WorldAA (arXiv:2612.13258) for world models across 4 task categories (T1-T4), 8 capability dimensions (C1-C8), and 5 model tracks spanning visual understanding, video generation, interactive world response, and robotic control. Use when inspecting WorldAAKit benchmark configs, tracks, or evaluation protocols. Do not use for text-LLM benchmarks (route to evaluating-llms-harness or opencompass) or NVIDIA Cosmos policy robotics evals (route to evaluating-cosmos-policy). Triggers on: worldaakit, worldaa, world model benchmark, arxiv 2612.13258, world modeling evaluation.
- **Boundary**: Gate Python environment/dependency installs (`pyproject.toml`), multi-GB benchmark dataset or model checkpoint downloads, GPU evaluations, and paid judge API runs with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Inspect `pyproject.toml`, `docs/`, `environments/`, `worldaakit_data/`, and `worldaakit_models/` before installing packages**
3. **Map your candidate model to the appropriate WorldAA task category (`T1–T4`), capability dimension (`C1–C8`), and track**
4. **Verify CUDA/GPU VRAM, simulation environment deps, and `THIRD-PARTY-NOTICES.md` before executing evaluation scripts**
5. **Keep benchmark credentials in `.env` (never committed) per `.env.example` and log reproducible evaluation seeds**
6. **Gate `pip install`, benchmark dataset/weight pulls, long GPU runs, and external judge API calls with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
