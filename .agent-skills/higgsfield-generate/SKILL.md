---
version: 0.12.0
name: higgsfield-generate
description: |
  Generate images/videos/3D assets/audio via Higgsfield AI. Defaults:
  GPT Image 2.5 for image/design/text, Seedance 2.5 for
  video, Nano Banana 2/Lite/Pro for character/reference
  images, Marketing Studio for ads, Seed Audio 1.0 for audio.
  Use when: "generate an image", "make a video", "animate
  this photo", "image-to-video", "edit/stylize/remix this
  image", "reframe this video", "edit this video from a
  sketch", "create a 3D model/GLB", "create a sound effect",
  "make music", "text-to-audio", "create an ad", "make a UGC
  video", "unboxing", "presenter video", "import product from
  URL", or "analyze video virality". Supports generic generation,
  workflows, Marketing Studio, and Virality Predictor.
  Chain with higgsfield-soul-id for face/identity consistency.
  NOT for: Soul training, brand systems/brandbooks (use
  higgsfield-brandkit), photoshoots, cards, YouTube thumbnails
  (use higgsfield-youtube-thumbnail), explainers (use
  higgsfield-video-explainer), playable games/assets (use
  higgsfield-websites), or TTS.
argument-hint: "[prompt-or-analysis-request] [--model <name>] [--image|--video <path-or-id>]"
allowed-tools: Bash
---

# Higgsfield Generate

Submit jobs to any Higgsfield model. Wraps the `higgsfield` CLI. Covers generic image/video/3D/audio generation, Marketing Studio (branded ads, avatars, products, hooks, settings), and, secondarily, Virality Predictor video scoring.

## Step 0 — Bootstrap

Before any other command:

1. If `higgsfield` is not on `$PATH`, ask the user to install it after inspecting the official installer script from `https://github.com/higgsfield-ai/cli`:
   ```bash
   TMP_INSTALLER="$(mktemp)"
   curl -fsSL https://raw.githubusercontent.com/higgsfield-ai/cli/main/install.sh -o "$TMP_INSTALLER"
   less "$TMP_INSTALLER"   # review the script before executing
   sh "$TMP_INSTALLER"
   rm -f -- "$TMP_INSTALLER"
   ```
2. If `higgsfield account status` fails with `Session expired` / `Not authenticated`, ask the user to run `higgsfield auth login` (interactive) and wait for confirmation.


## UX Rules

1. Be concise. No raw IDs, no JSON dumps in chat. Print the media URL for generated assets, or the text summary for Virality Predictor.
2. No internal jargon. Don't narrate "calling higgsfield cost", "polling job".
3. Detect the user's language from the first message and reply in it. Technical args (`--aspect_ratio 16:9`) stay English.
4. Don't batch-ask. Pick a sane default model and ask one thing at a time only if genuinely missing.
5. Don't pre-estimate cost or optimize for cheaper models unless the user asks. Prefer the quality default first.
6. Pass `--wait` to `generate create` so the command blocks until done and prints the result URL itself. Avoid the two-step `create` → `wait` pattern.

## Discovery guardrail

When looking for a Higgsfield feature/model, do not rely only on semantic search or CLI `--help`:

- Run an unfiltered `higgsfield model list --json` first and inspect likely `job_set_type` names. If the user says a model exists, trust that signal and verify with the full model list before answering.
- Workflows are separate from models. Discover them with `higgsfield workflow list` and inspect params with `higgsfield workflow get <workflow_name>`.

## Core defaults & route-outs

Start with the 5 core defaults unless the brief requires a specialist (full lineup and IDs in `references/model-catalog.md`, or `higgsfield model list --json | jq`):

- **GPT Image 2.5** (`gpt_image_2_5`) → default image model (general generation, graphic design, UI, banners, typography, on-image text, packaging/label concepts).
- **Seedance 2.5** (`seedance_2_5`) → SOTA default video model (serious motion, multi-shot, image-to-video, `t2v`/`omni_reference`/`video_edit`/`video_extension`, 4–30s up to 1080p; use `seedance_2_0` for native 4K). Do not downgrade to Seedance 1.5 just because its duration enum is easier to read; validate Seedance 2.5 first.
- **Nano Banana 2/Lite/Pro** (`nano_banana_2`, `nano_banana_2_lite`, `nano_banana_pro`) → character, cartoon, stylized, and reference-driven image work (Lite for speed/cost, Pro for harder briefs).
- **Marketing Studio** (`marketing_studio_video`, `marketing_studio_image`, `dtc-ads`) → ads, UGC, product demos, unboxing, TV spots, presenter videos, and brand/product workflows.
- **Seed Audio 1.0** (`seed_audio`) → default audio model (text-to-audio, voice-style, SFX, ambience, foley, music-like audio; use `sonilo_music` or `mirelo_text_to_audio` only when requested or specialist legacy behavior is needed).

**Explicit sibling route-outs (do NOT handle here):**

- Brand identity, logo system, palette, typography, brandbook, packaging system, or signage → `higgsfield-brandkit`
- YouTube thumbnail, Shorts cover, or Instagram video cover → `higgsfield-youtube-thumbnail`
- Brand product visual (Pinterest pin, lifestyle, hero banner, ad pack, virtual try-on) → `higgsfield-product-photoshoot`
- Complete narrated explainer from a topic, story, or document → `higgsfield-video-explainer`
- 3D asset within a playable game or game-wide asset system → `higgsfield-websites` (`--type game`; retired `higgsfield-game-generation` resolves there). Standalone 3D mesh/GLB from 1–4 object photos stays here (`multi_image_to_3d` with `--should_texture true`).
- Sketch/timestamp video edit (`draw_to_video`) or video aspect-ratio reframing (`reframe`) → workflows, not models; see `references/workflows.md`.

## Workflow — generic generation

1. **Pick a model & validate quickly.** Map display names via `higgsfield model list --json | jq` and `references/model-catalog.md`. If unsure of params, run `higgsfield model get <jst> --json` once and validate the preferred model before falling back to an older one. Use schema defaults otherwise; the server returns `adjustments` for non-fatal coercions and a structured error for invalid declared-param values.
2. **Pass media inputs straight to flags.** Media flags accept a local file path (auto-uploaded) or a UUID (upload ID or previous job ID; no pre-upload needed). Each model declares accepted media roles or `*_references` params — see `references/media-inputs.md`.
3. **Submit and wait in one shot.** Run `higgsfield generate create <jst> [--prompt "..."] [media flags] [param flags] --wait` (tunables: `--wait-timeout 20m` default 10m, `--wait-interval 5s` default 3s).
   - Workflows: `higgsfield generate workflow <workflow_name> ... --wait`; cost check: `higgsfield generate cost workflow <workflow_name> ...`.
   - Retrospection / rejoining: `higgsfield generate list --json`, `higgsfield generate get <id> --json`, and `higgsfield generate wait <id>`.
4. **Deliver.** For generated media and 3D assets, return the primary result URL plus a one-line summary (model, duration if video; GLB/asset URL for 3D). For Virality Predictor, return scores, business interpretation, and the Open report link without `.glb`/`.bin`/region-table internals.

## Media flags

| Flag | Purpose | Models that accept it |
|---|---|---|
| `--image <path-or-id>` | reference image | most image models, `grok_video_v15`, `multi_image_to_3d`, `seedance_2_0`, `seedance_2_5`, `veo3`, `marketing_studio_video` |
| `--start-image <path-or-id>` | first frame for image-to-video | `grok_video_v15`, `kling3_0`, `kling3_0_turbo`, `kling2_6`, `veo3_1`, `seedance_2_0`, `seedance_2_5`, `marketing_studio_video` |
| `--end-image <path-or-id>` | last frame for transitions | `kling3_0`, `seedance_2_0`, `seedance_2_5`, `marketing_studio_video` |
| `--video <path-or-id>` | reference or analyzed video | `seedance_2_0`, `seedance_2_5`, `brain_activity` |
| `--audio <path-or-id>` | reference audio (lipsync, soundtrack match) | `seedance_2_0`, `seedance_2_5` (reference input; distinct from generating output audio) |

For reference-array models, explicit flags are `--image-references`, `--video-references`, and `--audio-references` (`--image`, `--video`, `--audio` are short aliases when exposed). See `references/media-inputs.md` for full role rules.

## Common params

Flags pass through to model schema (`higgsfield model get <jst>`):

```bash
higgsfield generate create gpt_image_2_5 --prompt "neon city at dusk" --aspect_ratio 16:9 --resolution 2k --wait
higgsfield generate create nano_banana_2 --prompt "anime character concept, expressive pose" --image ./ref.png --wait
higgsfield generate create seedance_2_5 --prompt "camera dollies in" --mode omni_reference --start-image ./first.png --duration 12 --resolution 1080p --wait
higgsfield generate create grok_video_v15 --prompt "cinematic handheld shot, neon rainy street" --start-image ./image.png --duration 5 --resolution 720p --wait
higgsfield generate create text2image_soul_v2 --prompt "..." --soul-id <soul_ref_id> --quality 2k --wait
higgsfield generate create multi_image_to_3d --image ./front.png --image ./side.png --should_texture true --wait
higgsfield generate create seed_audio --prompt "cinematic rain ambience with distant thunder" --wait
higgsfield generate create sonilo_music --prompt "cinematic synthwave track" --duration 12 --wait
higgsfield generate create mirelo_text_to_audio --prompt "glass breaking in a large hall" --duration 4 --wait
```

- **Machine-readable output:** Add `--json` (`--wait --json` returns final job objects; without `--wait`, returns job IDs).
- **Stdin prompt:** `echo "..." | higgsfield generate create z_image --wait`.
- **Soul image quality (`text2image_soul_v2`, `soul_cinematic`):** Pass `--quality 1.5k` or `2k` (mapped to `720p`/`1080p` by `--aspect_ratio`). `soul_location` uses fixed dimensions per aspect ratio.

## Marketing Studio

Use `marketing_studio_video`, `marketing_studio_image`, or `higgsfield marketing-studio dtc-ads generate` for branded ads, avatars, products/webproducts, brand kits, ad references, hooks/settings, and Click-to-Ad URL flows (ask one question per phase; pass `avatars` and `product_ids` via `@file.json`; `--hook_id`/`--setting_id` apply only to `marketing_studio_video` UGC/review modes and are mutually exclusive with ad references; `--format-id` is mandatory for `dtc-ads`). Discover existing entities via `higgsfield marketing-studio <avatars|products|hooks|settings|ad-references|brand-kits|ad-formats> list --json` and follow `references/marketing-modes.md`, `references/marketing-avatars.md`, `references/marketing-products.md`, `references/marketing-setup-items.md`, `references/marketing-ad-references.md`, `references/marketing-brand-kits.md`, and `references/marketing-dtc-ads.md`.

## Virality Predictor video scoring

Use Virality Predictor (`job_set_type`: `brain_activity`) whenever the user wants to analyze a finished video, score an ad, or evaluate hook, attention, retention, or distraction risk—classify by video-analysis intent and `--video` input even though it appears under text/analysis models and outputs a text report. No `--prompt` is needed; pass exactly one video:

```bash
higgsfield generate create brain_activity --video ./creative.mp4 --wait
```

Deliver the overall score, peak hook second, sustain score, strongest/weakest regions (higher Visual/Auditory/Language/Attention = stronger stimulus; lower Default Mode = less mind-wandering), and the `Open report` URL (`https://<app-domain>/apps/virality-predictor?resultJobId=<job_id>`). Keep raw artifacts (`brain_example_url`, `vertexMapBinaryUrl`, `vertexMapUrl`, `.glb`, `.bin`) out of normal chat output unless explicitly asked:

```text
Overall score: 44/100
Peak hook: 49% at 1s
Sustain: 89%
Strongest region: Visual Cortex
Risk: Default Mode is high, which can indicate mind-wandering.

Open report: <report_url>
```

## Errors

- `Missing required params: prompt` → user gave no prompt; ask for it.
- `Missing required params: medias` on `brain_activity` / Virality Predictor → pass exactly one video via `--video <path-or-id>`.
- `Invalid values: aspect_ratio=99:99 (allowed: ...)` → bad enum; pick from allowed.
- `Unknown params: foo` → schema doesn't accept that flag; check `higgsfield model get <jst>` (for `hook_id`/`setting_id`, the model/mode does not support Marketing Studio setup items).
- `Session expired` → `higgsfield auth login`.

See `references/troubleshooting.md` for more.

## Reference docs

Load on demand:

- `references/model-catalog.md` — picking the right model for the task
- `references/workflows.md` — `draw_to_video` and `reframe` workflow generation
- `references/prompt-engineering.md` — writing prompts that work
- `references/media-inputs.md` — image/video/audio reference flows and Virality Predictor video analysis
- `references/troubleshooting.md` — common errors and fixes
- `references/marketing-avatars.md` — preset vs custom avatars
- `references/marketing-products.md` — URL fetch vs manual product create
- `references/marketing-setup-items.md` — hooks/settings discovery and usage
- `references/marketing-ad-references.md` — ad reference videos (create/list/get)
- `references/marketing-brand-kits.md` — brand kits (fetch from URL, list, get)
- `references/marketing-dtc-ads.md` — DTC Ads Engine (`dtc-ads generate`)
- `references/marketing-modes.md` — every Marketing Studio mode, Click-to-Ad, and CLI notes
