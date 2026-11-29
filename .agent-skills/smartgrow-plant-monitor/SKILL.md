---
name: smartgrow-plant-monitor
description: >
  Operate LucasValimPereira/smartgrow-ai-plant-monitor, an AI-based desktop monitoring and computer vision system for tracking plant growth, leaf health, and environmental conditions. Use when analyzing time-lapse plant photography, detecting chlorosis or wilting symptoms, and logging growth metrics. Do not use for automated pesticide dispensing or industrial greenhouse HVAC control. Triggers on: smartgrow, plant monitor, ai plant health, leaf disease detection, LucasValimPereira.
allowed-tools: Read Glob Grep Bash
compatibility: Python 3.10+, OpenCV, computer vision desktop sensors. Preflight runs offline in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/LucasValimPereira/smartgrow-ai-plant-monitor
  upstream_commit: fb917104cca24a636cddd67d105b5556a56030b8
  pinned_at: "2026-11-28"
---
# SmartGrow AI Plant Monitor (`LucasValimPereira/smartgrow-ai-plant-monitor`)

Source-pinned operator guide for `LucasValimPereira/smartgrow-ai-plant-monitor` (MIT), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate LucasValimPereira/smartgrow-ai-plant-monitor, an AI-based desktop monitoring and computer vision system for tracking plant growth, leaf health, and environmental conditions. Use when analyzing time-lapse plant photography, detecting chlorosis or wilting symptoms, and logging growth metrics. Do not use for automated pesticide dispensing or industrial greenhouse HVAC control. Triggers on: smartgrow, plant monitor, ai plant health, leaf disease detection, LucasValimPereira.
- Triggers on: smartgrow, plant-monitor, computer-vision, agritech, iot-camera.
- Route out where appropriate to specialized ecosystem tools.

## Instructions

1. **Run offline preflight first** to confirm tool availability and pinned file integrity:
   ```bash
   python3 scripts/preflight.py --json
   ```

2. **Verify installation channels & environment prerequisites**:
   - Official repository: `git clone https://github.com/LucasValimPereira/smartgrow-ai-plant-monitor`
   - Upstream commit pin: `fb917104cca24a636cddd67d105b5556a56030b8` (2026-11-28)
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
