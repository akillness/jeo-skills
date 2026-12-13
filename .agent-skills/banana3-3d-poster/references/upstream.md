# Upstream Provenance: `maobao-ai/banana3-3d-poster`

- **Repository**: <https://github.com/maobao-ai/banana3-3d-poster>
- **Pinned Commit**: `1985cb27f5a306351f27be22b8b3b25a1000e083` (`2026-12-13`)
- **License**: `MIT`
- **Primary Interface**: `workflow`

## Installation & Setup Channels

- Repository: `git clone https://github.com/maobao-ai/banana3-3d-poster.git`
- Dependencies: `pip install -r requirements.txt` + `ffmpeg` + HyperFrames
- Skill & docs: `SKILL.md`, `README.md`, `README_en.md`, `references/`, `scripts/`

## Key Architecture & Concepts

- **Spatial Typography Multi-Plate 3D**: Separates foreground/subject/typography/background into Z-depth plates for commercial text-behind-subject posters.
- **5-Dimension Selling-Point Art Direction**: Combines copy, 50 curated commercial fonts, silhouette-aware placement, material styling, and Apple-gray/dark stages.
- **Rate-Limit-Safe Extraction**: Caps Nano Banana 3 RGBA layer calls at 3 concurrent requests to avoid API throttling and preserve subject pixels.
- **Boundaries**: Route non-typography scenic depth reels to `banana3-25d-parallax`, Live2D rigs to `langcore-live2d-studio`, and Blender Cycles rebuilds to `unrender`.
