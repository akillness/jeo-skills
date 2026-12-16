# Upstream Provenance: `museaigen/awesome-muse-prompts`

- **Repository**: <https://github.com/museaigen/awesome-muse-prompts>
- **Pinned Commit**: `9e71531562677a19e198483f8c03cf6e703e11f9` (`2026-12-16`)
- **License**: `MIT`
- **Primary Interface**: `workflow`

## Installation & Setup Channels

- Repository: `git clone https://github.com/museaigen/awesome-muse-prompts.git`
- Structured dataset: `data/prompts.json` (106 curated entries: 97 Muse Video + 9 Muse Image)
- Bilingual topic indices: `topics/*.md` and `topics/*.zh.md` across 9 topic collections (`README.md` / `README_ZH.md`)

## Key Architecture & Concepts

- **9 Topic Collections**: `fashion-closeup-video`, `cinematic-story-drama`, `80s-90s-retro-video`, `ancient-chinese-aesthetics`, `boyfriend-pov-video`, `dance-choreography`, `documentary-landscapes`, `selfie-vlog-video`, and `transitions-outfit-change`.
- **Structured JSON Querying**: Filter prompt templates, motion/lighting descriptions, and source credits locally from `data/prompts.json` via Python or `jq`.
- **Attribution & Service Boundary**: Keep zero upstream JSON dataset or cover images vendored in `jeo-skills`; keep sponsor/hosted generation links (`museaigen.com`, `ai2key.com`) strictly opt-in.
- **Boundaries**: Route 3D camera/cut motion blocking to `cpp-motion-guide` or `video-motion-previs`, and programmatic timeline rendering to `video-production` or `remotion`.
