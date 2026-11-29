---
name: biosignal-llm-rl
description: >
  Operate brainintelli/BioSignal-Guided-LLM-Reinforcement-Learning, an experimental research framework for biosignal-guided reinforcement learning in LLM agents using organoid neural recordings and EEG feedback loops. Use when preprocessing neural signal arrays, computing reward shaping from biological data, or fine-tuning language models with neuro-feedback. Do not use for clinical medical diagnostics. Triggers on: biosignal llm rl, organoid rl, eeg llm, neural feedback rl, brainintelli.
allowed-tools: Read Glob Grep Bash
compatibility: Python 3.10+, PyTorch, NumPy, SciPy, offline biosignal arrays. Preflight runs offline in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/brainintelli/BioSignal-Guided-LLM-Reinforcement-Learning
  upstream_commit: e7890b441cced4b923e2acba20e1b61e56d363d5
  pinned_at: "2026-11-24"
---
# BioSignal-Guided LLM RL (`brainintelli/BioSignal-Guided-LLM-Reinforcement-Learning`)

Source-pinned operator guide for `brainintelli/BioSignal-Guided-LLM-Reinforcement-Learning` (MIT), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate brainintelli/BioSignal-Guided-LLM-Reinforcement-Learning, an experimental research framework for biosignal-guided reinforcement learning in LLM agents using organoid neural recordings and EEG feedback loops. Use when preprocessing neural signal arrays, computing reward shaping from biological data, or fine-tuning language models with neuro-feedback. Do not use for clinical medical diagnostics. Triggers on: biosignal llm rl, organoid rl, eeg llm, neural feedback rl, brainintelli.
- Triggers on: biosignal, eeg, organoid-intelligence, reinforcement-learning, llm-alignment.
- Route out where appropriate to specialized ecosystem tools.

## Instructions

1. **Run offline preflight first** to confirm tool availability and pinned file integrity:
   ```bash
   python3 scripts/preflight.py --json
   ```

2. **Verify installation channels & environment prerequisites**:
   - Official repository: `git clone https://github.com/brainintelli/BioSignal-Guided-LLM-Reinforcement-Learning`
   - Upstream commit pin: `e7890b441cced4b923e2acba20e1b61e56d363d5` (2026-11-24)
   - Upstream license: `MIT`

3. **Execute verified workflows & operations**:
   - Follow verified operator patterns documented in [references/upstream.md](references/upstream.md).
   - Maintain strict boundaries: verify sensitive mutations, respect credential boundaries, and isolate production environments.

4. **Gate sensitive mutating operations & respect boundaries**:
   - Gate mutating and external API publishing actions with explicit confirmation.
   - Never expose API tokens, credentials, or private data across unauthenticated endpoints.

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
