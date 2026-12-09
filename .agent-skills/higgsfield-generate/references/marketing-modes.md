# Marketing Studio Modes

Current mode values for `marketing_studio_video` `--mode`. The live schema is the source of truth, so run `higgsfield model get marketing_studio_video` if validation fails.

| `--mode` slug | Human-readable label | Hook/setting | Best for |
|---|---|---|---|
| `ugc` | UGC | ✅ | Default. Casual, organic-feel content from a presenter. |
| `ugc_how_to` | Tutorial | ✅ | "Here's how to use this." Tutorial / explainer. |
| `ugc_unboxing` | Unboxing | ✅ | "Just got this in the mail." Unboxing reveal. |
| `product_showcase` | Product Showcase | ❌ | Clean product highlight, polished. |
| `product_review` | Product Review | ✅ | Presenter giving an opinion on the product. |
| `tv_spot` | TV Spot | ❌ | Broadcast-style commercial. Higher production. |
| `wild_card` | Wild Card | ❌ | Experimental, model picks the vibe. |
| `ugc_virtual_try_on` | UGC Virtual Try On | ✅ | Person trying on clothing/accessories — UGC vibe. |
| `virtual_try_on` | Pro Virtual Try On | ❌ | Same but more polished, model-driven. |

The "Hook/setting" column shows whether `--hook_id` and `--setting_id` are valid for that mode. Modes marked ❌ ignore or reject setup items.

**Default when the user doesn't specify:** `ugc`.

## Picking flow

- "Looks like a real person filmed on phone" → `ugc` family (`ugc`, `ugc_unboxing`, `ugc_virtual_try_on`, `ugc_how_to`)
- "Polished broadcast commercial" → `tv_spot`
- "Show the product itself, less presenter" → `product_showcase`
- "Presenter giving an opinion" → `product_review`
- "Try clothing on someone" → `virtual_try_on` (polished) or `ugc_virtual_try_on` (organic feel)
- "Surprise me / something different" → `wild_card`

## Other parameters

For `marketing_studio_video`, the API accepts:

- `aspect_ratio`: `auto`, `21:9`, `16:9`, `4:3`, `1:1`, `3:4`, `9:16` (default `16:9`).
- `duration`: integer ≥ 4 seconds. No fixed cap; check `higgsfield model get marketing_studio_video` for the current upper bound.
- `resolution`: `480p` or `720p` (default `720p`).
- `generate_audio`: boolean (default `false`). Generates audio for the video.
- `avatars`: array of `{id, type}` where `type` is `preset` or `custom`. See `marketing-avatars.md`.
- `product_ids`: array of product UUIDs (from `higgsfield marketing-studio products fetch` or `create`). See `marketing-products.md`.
- `hook_id`: optional Marketing Studio setup hook UUID. See `marketing-setup-items.md`.
- `setting_id`: optional Marketing Studio setup setting UUID. See `marketing-setup-items.md`.
- `medias`: optional reference images with role `image`, `start_image`, or `end_image`.
- `feature: "click_to_ad"`: when generating from a single landing-page URL (Click-to-Ad flow).
- `product: { id?, url? }`: alternative single-product reference; the URL flow auto-fetches.

## URL-driven Click-to-Ad shortcut

For `marketing_studio_video` driven by a product URL (no manual product create / fetch):

```bash
# 1. Trigger fetch (returns the product id; polls until import done)
higgsfield marketing-studio products fetch --url https://shop.example.com/sneakers --wait

# 2. Generate the marketing video against the same URL — backend reuses the entity
higgsfield generate create marketing_studio_video \
  --url https://shop.example.com/sneakers \
  --mode ugc \
  --duration 15 \
  --aspect_ratio 9:16 \
  --wait
```

Repeated fetches for the same URL dedupe — the backend reuses any existing non-failed entity.

## Agent UX & CLI notes

- **One question per phase.** Do not ask product, avatar, and mode upfront in a single batch.
- **JSON array flags:** `product_ids` and `avatars` are JSON arrays; pass them via `@/path/to/file.json` (never pass a bare UUID to `--product_ids`).
- **Audio & timeout:** `--generate-audio true` is supported on `marketing_studio_video` (unlike `seedance_2_0`). Bump `--wait-timeout 30m` for longer ad runs.
- **Marketing image generation:** Use `marketing_studio_image` with `--prompt`, `--aspect_ratio`, `--resolution`, and `--wait` (do not pass `--hook_id` or `--setting_id`, which are video-only).

```bash
higgsfield generate create marketing_studio_image \
  --prompt "..." \
  --aspect_ratio 1:1 \
  --resolution 2k \
  --wait
```
