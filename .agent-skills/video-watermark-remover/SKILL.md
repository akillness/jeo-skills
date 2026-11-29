---
name: video-watermark-remover
description: >
  Operate xuliang2024/video-watermark-remover, an AI-powered video watermark and hardcoded subtitle removal pipeline using spatial-temporal inpainting models and FFmpeg. Use when erasing fixed or floating logos, removing burned-in subtitles, or cleaning video backgrounds. Do not use for copyright infringement or illicit asset scrubbing. Triggers on: video watermark remover, subtitle remover, watermark inpainting, clean video logo, xuliang2024.
allowed-tools: Read Glob Grep Bash
compatibility: Python 3.10+, PyTorch, OpenCV, FFmpeg. Preflight runs offline in Python 3.10+.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/xuliang2024/video-watermark-remover
  upstream_commit: ff80d518c175d92fe1e600b0d38645776eab61a5
  pinned_at: "2026-11-27"
---
# Video Watermark Remover (`xuliang2024/video-watermark-remover`)

Source-pinned operator guide for `xuliang2024/video-watermark-remover` (Apache-2.0), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate xuliang2024/video-watermark-remover, an AI-powered video watermark and hardcoded subtitle removal pipeline using spatial-temporal inpainting models and FFmpeg. Use when erasing fixed or floating logos, removing burned-in subtitles, or cleaning video backgrounds. Do not use for copyright infringement or illicit asset scrubbing. Triggers on: video watermark remover, subtitle remover, watermark inpainting, clean video logo, xuliang2024.
- Triggers on: video-watermark, subtitle-remover, deep-learning-inpainting, video-cleaning, ffmpeg.
- Route out where appropriate to specialized ecosystem tools.

## Instructions

1. **Run offline preflight first** to confirm tool availability and pinned file integrity:
   ```bash
   python3 scripts/preflight.py --json
   ```

2. **Verify installation channels & environment prerequisites**:
   - Official repository: `git clone https://github.com/xuliang2024/video-watermark-remover`
   - Upstream commit pin: `ff80d518c175d92fe1e600b0d38645776eab61a5` (2026-11-27)
   - Upstream license: `Apache-2.0`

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
