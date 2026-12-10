---
name: machinas-ugc-studio
description: >
  Operate machina-exm/machinas-ugc-studio, a local-first AI UGC production studio (React 19, Bun 1.2+, SQLite, FFmpeg on http://127.0.0.1:7777) and 4 bundled agent skills (ugc-teardown, ugc-ref-prompt, ugc-scriptwriter, ugc-montage) spanning Research, Script, Images, @Audio1-locked Clips, Audio, and -14 LUFS 9:16 Montage. Use when running bun run setup / dev / start, tearing down winning TikTok/Reels ads, generating text-only creator prompts, writing 3x1x2 UGC script matrices, or mastering 9:16 captions. Do not use for standalone Higgsfield CLI shoots (route to higgsfield-generate). Triggers on: machinas-ugc-studio, ugc-teardown, ugc-ref-prompt, ugc-scriptwriter, ugc-montage, local ugc studio.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream runs on Bun 1.2+, ffmpeg/ffprobe, Python 3.9+ (optional whisper/mlx_whisper), and VidLab/Apify API keys.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/machina-exm/machinas-ugc-studio
  upstream_commit: 833432c482de050abb2893d619319767e9c3bbab
  pinned_at: "2026-12-10"
---
# Machina's UGC Studio (`machina-exm/machinas-ugc-studio`)

Source-pinned operator guide for `machina-exm/machinas-ugc-studio` (MIT), providing verified workflows for the local Bun/SQLite/FFmpeg UGC production studio, its 4 upstream skills, and offline manifest preflight checks.

## When to use this skill

- Operate machina-exm/machinas-ugc-studio, a local-first AI UGC production studio (React 19, Bun 1.2+, SQLite, FFmpeg on http://127.0.0.1:7777) and 4 bundled agent skills (ugc-teardown, ugc-ref-prompt, ugc-scriptwriter, ugc-montage) spanning Research, Script, Images, @Audio1-locked Clips, Audio, and -14 LUFS 9:16 Montage. Use when running bun run setup / dev / start, tearing down winning TikTok/Reels ads, generating text-only creator prompts, writing 3x1x2 UGC script matrices, or mastering 9:16 captions. Do not use for standalone Higgsfield CLI shoots (route to higgsfield-generate). Triggers on: machinas-ugc-studio, ugc-teardown, ugc-ref-prompt, ugc-scriptwriter, ugc-montage, local ugc studio.
- Boundary: Never print or commit `VIDLAB_API_KEY` or `APIFY_TOKEN` from `.env`; VidLab and Apify API calls spend paid credits; synthesize original personas rather than copying real people's faces; gate `bun run setup`, paid API runs, `npx skills add`, and remote Cloudflare Tunnel/Docker exposure (`STUDIO_ALLOW_HOST`) with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Verify Bun (`1.2+`), `ffmpeg`, `ffprobe`, and Python (`3.9+`) before cloning `machina-exm/machinas-ugc-studio`**
3. **Configure secrets safely: `cp .env.example .env` and prompt the user to populate `VIDLAB_API_KEY` and `APIFY_TOKEN` locally without echoing secrets in logs or chat**
4. **Install and launch the local loopback studio (`http://127.0.0.1:7777`) on demand:**
   - `bun run setup && bun run dev` (or `bun run start` / `bun run typecheck`)
5. **Follow the 4 upstream skills across the 6-stage pipeline:**
   - `ugc-teardown`: vision + audio ad teardown JSON/Markdown cards
   - `ugc-ref-prompt`: inspiration pins -> `< 2,000`-char original creator/product text prompts
   - `ugc-scriptwriter`: `3 Hooks x 1 Body x 2 CTAs` direct-response testing matrices
   - `ugc-montage`: dead-air trim (`<= 0.35s`), `-14 LUFS` audio mastering, and native 9:16 captions
6. **Gate `bun run setup`, `npx skills add` installs, paid VidLab/Apify generations, and remote `STUDIO_ALLOW_HOST` tunnels with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
