# Upstream Provenance: `maobao-ai/banana3-25d-parallax`

- **Repository**: <https://github.com/maobao-ai/banana3-25d-parallax>
- **Pinned Commit**: `99b63f38c471f8da32fd140ee01036c31a0a2b57` (`2026-12-11`)
- **License**: `MIT`
- **Primary Interface**: `workflow`

## Installation & Setup Channels

- Repository: `git clone https://github.com/maobao-ai/banana3-25d-parallax.git`
- Python dependencies: `pip install -r requirements.txt` (`pillow`, `numpy`, `opencv-python`) + `ffmpeg`
- Upstream skill & docs: `SKILL.md`, `README.md`, `README_en.md`

## Key Architecture & Concepts

- **Adaptive 3-6 Depth Plane Decomposition**: Analyses foreground/midground/background planes, static rain/reflections, and occlusion order before generating layers.
- **Rate-Limit-Safe RGBA Extraction**: Caps Nano Banana 3 `image-generator` batches to max 3 concurrent calls for native 4-channel transparent PNGs.
- **60fps Perspective Projection**: Renders locked-pixel `low`/`medium`/`high` 3D camera parallax MP4s with atmospheric FX inside `YYYYMMDD_HHMMSS` folders.
- **Boundaries**: Route Live2D rigging to `langcore-live2d-studio`, Three.js web scenes to `threejs-cinematic-scenes`, and Blender code rebuilds to `unrender`.
