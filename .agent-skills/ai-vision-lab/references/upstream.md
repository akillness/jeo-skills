# Upstream Provenance: `borealisalastor-byte/ai-vision-lab`

- **Repository**: <https://github.com/borealisalastor-byte/ai-vision-lab>
- **Pinned Commit**: `65ebe5151e52434eff8ff0d94fa6ede379f5b4a6` (`2026-12-11`)
- **License**: `AGPL-3.0`
- **Primary Interface**: `hybrid`

## Installation & Setup Channels

- Repository: `git clone https://github.com/borealisalastor-byte/ai-vision-lab.git`
- Release artifacts (`v2.0.0`): `ai-vision-lab-191.zip`, `omni191.onnx`, `coco.onnx`
- Python entrypoints: `config.py`, `run_all.py`, `run_advanced.py`

## Key Architecture & Concepts

- **191-Class Browser Vision**: Runs YOLO-World via ONNX Runtime Web/WASM locally in the browser across image, live camera, and batch folder modes.
- **Persistent Tracking & CSV Export**: Assigns persistent tracking IDs in camera streams and exports structured CSV detection tables across image batches.
- **AGPL-3.0 Isolation**: Treated purely as a source-pinned external operator with zero upstream source vendored.
- **Boundaries**: Route SAM segmentation masks to `segment-anything-model` and document OCR extraction to `indra-ocr`.
