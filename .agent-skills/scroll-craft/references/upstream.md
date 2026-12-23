# Upstream Provenance: `nateherkai/scroll-craft`

- **Repository**: <https://github.com/nateherkai/scroll-craft>
- **Plugin**: `nateherk-design` (`v0.3.1` in `.claude-plugin/marketplace.json`)
- **Branch**: `main`
- **Pinned Commit**: `75d81f74e83692add18cd7a8a8e078b8a887a579` (`2026-09-30T13:31:41Z`)
- **Pinned At**: `2026-12-23`
- **Verified License**: `MIT` (`LICENSE`)

## Upstream Components Inspected

- `plugins/nateherk-design/skills/scroll-craft/` contains `SKILL.md`, `CHANGELOG.md`, `engine/`, `references/`, `scripts/`, and `templates/`.
- `EXAMPLES.md` records the 6-dimension uniqueness registry (`grammar`, `nav treatment`, `hero device`, `act-sequence shape`, `close pattern`, `signature move`) across prior builds (`perkform`, `nateherk`, `agency`, `saas`, `vesper-v2`, `descent`, `airfield`, `pigment`, etc.). New builds must differ from every prior row on at least 4 of 6 dimensions.
- `scripts/encode.sh` prepares audio-stripped, dense-GOP scrubbing MP4s (`1080p -g 8 crf 20` desktop; `720p -g 4 crf 24` mobile; `SCROLLCRAFT_CRF` override for grain-heavy footage) and requires a full FFmpeg build.

## Security & Credential Caveats

- Inspected via GitHub API on `2026-12-23` with zero IOCs, zero Unicode tag/BiDi characters, and zero native binaries.
- Upstream includes `.env.example` (omitted from `source.json` because `preflight.py` intentionally blocks `.env*` paths). Gate optional paid `kie.ai` generation behind user approval and never commit real API keys.

## Sibling Routing

- General Framer Motion UI transitions -> `motion-primitives`
- Keyframe timeline editor -> `theatre-js`
- Video/launch-film authoring -> `cinetic`, `remotion-best-practices`
- Three.js/R3F scenes -> `threejs-fundamentals`, `react-three-fiber`
