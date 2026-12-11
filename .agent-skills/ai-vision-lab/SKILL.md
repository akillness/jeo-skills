---
name: ai-vision-lab
description: >
  Operate borealisalastor-byte/ai-vision-lab (Vestra Studio, AGPL-3.0), a local 191-class YOLO-World + ONNX Runtime Web vision workspace supporting single-photo detection, live camera object tracking with persistent IDs, and batch image folder scanning to CSV completely in-browser without cloud uploads. Use when configuring Vestra browser/ONNX detection (`omni191.onnx`, `coco.onnx`) or running upstream Python export/test scripts (`config.py`, `run_all.py`). Do not vendor AGPL-3.0 upstream source files, and route pixel segmentation masks to segment-anything-model or OCR to indra-ocr. Triggers on: ai-vision-lab, vestra studio, omni191.onnx, yolo-world wasm, 191 classes.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream runs in browser via ONNX Runtime Web + WASM or locally with Python ONNX export/pipeline scripts (AGPL-3.0).
license: AGPL-3.0
metadata:
  version: "1.0.0"
  source: https://github.com/borealisalastor-byte/ai-vision-lab
  upstream_commit: 65ebe5151e52434eff8ff0d94fa6ede379f5b4a6
  pinned_at: "2026-12-11"
---
# Vestra Studio / AI Vision Lab (`borealisalastor-byte/ai-vision-lab`)

Source-pinned operator guide for `borealisalastor-byte/ai-vision-lab` (`AGPL-3.0`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate borealisalastor-byte/ai-vision-lab (Vestra Studio, AGPL-3.0), a local 191-class YOLO-World + ONNX Runtime Web vision workspace supporting single-photo detection, live camera object tracking with persistent IDs, and batch image folder scanning to CSV completely in-browser without cloud uploads. Use when configuring Vestra browser/ONNX detection (`omni191.onnx`, `coco.onnx`) or running upstream Python export/test scripts (`config.py`, `run_all.py`). Do not vendor AGPL-3.0 upstream source files, and route pixel segmentation masks to segment-anything-model or OCR to indra-ocr. Triggers on: ai-vision-lab, vestra studio, omni191.onnx, yolo-world wasm, 191 classes.
- **License & Boundary**: Upstream is `AGPL-3.0`; keep zero upstream code vendored here and gate ONNX model downloads (`omni191.onnx`, `coco.onnx`), `pip install`, and camera/folder scans with user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Review `AGPL-3.0` licensing terms and confirm zero upstream code is vendored into target proprietary repos without compliance**
3. **Inspect `config.py`, `run_all.py`, `run_advanced.py`, and release ONNX assets (`omni191.onnx`, `coco.onnx`) before executing**
4. **Choose image detection, live camera persistent-ID tracking, or batch CSV folder scan according to browser WASM vs Python CLI needs**
5. **Keep inference local (zero external image uploads) and verify CSV/JSON output schema paths cleanly**
6. **Gate release binary/model downloads, `pip install -r requirements.txt`, webcam access, and batch scans with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
