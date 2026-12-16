---
name: awesome-muse-prompts
description: >
  Operate museaigen/awesome-muse-prompts (MIT), a curated open-source catalog of 106 Muse Video (97) and Muse Image (9) AI prompts organized across 9 bilingual topic collections (`topics/*.md`, `topics/*.zh.md`) and a structured `data/prompts.json` dataset with visual previews and source attributions. Use when searching or adapting Muse Video / Muse Image prompt patterns, camera/lighting cues, or structured JSON prompt metadata across fashion, retro, documentary, choreography, or outfit-transition themes. Do not use for 3D camera blocking before video generation (route to cpp-motion-guide or video-motion-previs) or programmatic video assembly (route to video-production or remotion). Triggers on: awesome-muse-prompts, muse video prompts, muse image prompts, museaigen prompts, muse prompt json.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream is a static Markdown and JSON prompt catalog (`data/prompts.json`, `topics/*.md`) inspected locally via Python/jq/git.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/museaigen/awesome-muse-prompts
  upstream_commit: 9e71531562677a19e198483f8c03cf6e703e11f9
  pinned_at: "2026-12-16"
---
# Awesome Muse Prompts (`museaigen/awesome-muse-prompts`)

Source-pinned operator guide for `museaigen/awesome-muse-prompts` (`MIT`), providing structured prompt discovery workflows, attribution hygiene, and offline manifest preflight checks.

## When to use this skill

- Operate museaigen/awesome-muse-prompts (MIT), a curated open-source catalog of 106 Muse Video (97) and Muse Image (9) AI prompts organized across 9 bilingual topic collections (`topics/*.md`, `topics/*.zh.md`) and a structured `data/prompts.json` dataset with visual previews and source attributions. Use when searching or adapting Muse Video / Muse Image prompt patterns, camera/lighting cues, or structured JSON prompt metadata across fashion, retro, documentary, choreography, or outfit-transition themes. Do not use for 3D camera blocking before video generation (route to cpp-motion-guide or video-motion-previs) or programmatic video assembly (route to video-production or remotion). Triggers on: awesome-muse-prompts, muse video prompts, muse image prompts, museaigen prompts, muse prompt json.
- **License & Boundary**: `MIT` for the curated catalog metadata and Markdown docs; keep zero upstream `data/prompts.json` dump or preview images vendored in `jeo-skills`, preserve individual prompt creator credits, and separate optional paid third-party generation links (`museaigen.com`, `ai2key.com`) from local prompt research.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Select the matching topic collection under `topics/` (`fashion-closeup-video`, `cinematic-story-drama`, `80s-90s-retro-video`, `ancient-chinese-aesthetics`, `boyfriend-pov-video`, `dance-choreography`, `documentary-landscapes`, `selfie-vlog-video`, `transitions-outfit-change`, English or `.zh.md`)**
3. **Query `data/prompts.json` locally with Python or `jq` to filter by media type (video vs. image), topic, language, camera framing, or source attribution without scraping hosted gallery pages**
4. **Adapt extracted prompt structures (subject, motion, lighting, lens, transition cues) into original project prompts while preserving source attribution when reusing verbatim examples**
5. **Treat sponsor and one-click hosted generation links (`museaigen.com`, `ai2key.com`) as optional external services; never send user API keys or private assets there automatically**
6. **Gate `git clone` of the upstream dataset repository and any external image/video generation API calls with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
