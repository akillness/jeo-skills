---
name: remotion-best-practices
description: >
  Operate remotion-dev/skills (@remotion/skills v4.0.550, NOASSERTION / dual-tier Remotion License: free for individuals, nonprofits, evaluation, or companies with <=3 employees; Company License required for >3 employees) for general Remotion React video authoring: project scaffolding, deterministic useCurrentFrame/interpolate/spring compositions, timelines, Studio preview, @remotion/captions, CLI/still/OpenTimelineIO/Lambda rendering, and official best practices. Use when authoring or debugging Remotion React compositions, animations, captions, or render pipelines. Do not use for Ink Press / 2.5D shot-recipe promo cards (route to video-shotcraft), broad template/API/hybrid production briefs (route to video-production), Python LaTeX math animations (route to manim), or TypeScript generator diagram explainers (route to motion-canvas). Triggers on: remotion, remotion-best-practices, remotion-dev skills, react video composition, remotion studio, remotion render, remotion captions, remotion lambda.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream Remotion projects require Node.js, npm/npx, React, @remotion/cli, bundled Chromium, and FFmpeg.
license: NOASSERTION
metadata:
  version: "1.0.0"
  source: https://github.com/remotion-dev/skills
  upstream_commit: 5aa7ec5dea3e3f8dcb97345393b05a4f43648e1a
  pinned_at: "2026-12-20"
---
# Remotion Best Practices (`remotion-dev/skills`)

Source-pinned operator guide for `remotion-dev/skills` (`NOASSERTION`; dual-tier Remotion License), covering general Remotion React video authoring, Studio preview, captions, rendering, and offline manifest preflight checks.

## When to use this skill

- Operate remotion-dev/skills (@remotion/skills v4.0.550, NOASSERTION / dual-tier Remotion License: free for individuals, nonprofits, evaluation, or companies with <=3 employees; Company License required for >3 employees) for general Remotion React video authoring: project scaffolding, deterministic useCurrentFrame/interpolate/spring compositions, timelines, Studio preview, @remotion/captions, CLI/still/OpenTimelineIO/Lambda rendering, and official best practices. Use when authoring or debugging Remotion React compositions, animations, captions, or render pipelines. Do not use for Ink Press / 2.5D shot-recipe promo cards (route to video-shotcraft), broad template/API/hybrid production briefs (route to video-production), Python LaTeX math animations (route to manim), or TypeScript generator diagram explainers (route to motion-canvas). Triggers on: remotion, remotion-best-practices, remotion-dev skills, react video composition, remotion studio, remotion render, remotion captions, remotion lambda.
- **License & Boundary**: `NOASSERTION` — `remotion-dev/skills` has no root `LICENSE` file and maps to `remotion-dev/remotion/tree/main/packages/skills` under the **dual-tier Remotion License** (free for individuals, nonprofits, evaluation, or for-profit companies with `<= 3` employees; commercial Company License required for `> 3` employees). Keep zero upstream source or binaries vendored in `jeo-skills`. Named `remotion-best-practices` to avoid colliding with any local non-catalog `~/.agents/skills/remotion` Stitch walkthrough skill.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`** — check Node/npm/npx/`remotion`/`ffmpeg`/`git` availability and inspect any target project `package.json` for `remotion` and `@remotion/*` version alignment before scaffolding or editing.
2. **Enforce deterministic React frame rendering**: isolate `useCurrentFrame()` to small leaf components, derive all frame counts from `useVideoConfig().fps`, and drive motion strictly with `interpolate()`, `Easing.bezier()`, `Easing.spring()`, and `<Sequence>`/`<Series>` — refactor CSS transitions/animations, Tailwind animation classes, `Math.random()`, and `Date.now()`.
3. **Scaffold and preview cleanly**: inspect hidden files (`.git`, `.env`) before `npx create-video@latest`, preserve user edits made outside the chat, and open `npx remotion studio` (or `--no-open` when attaching an in-app browser) early so compositions can be verified interactively.
4. **Structure captions and rich media with typed contracts**: keep captions in `@remotion/captions` `Caption[]` JSON for transcription, SRT import, and animated word/page display; consult [references/rule-summary.md](references/rule-summary.md) for maps, multimedia, interactivity, and `@remotion/player` boundaries.
5. **Render explicitly and safely**: list IDs with `npx remotion compositions` and always pass the composition ID to `npx remotion render [composition-id] out/video.mp4` (plus `--props`, `--frames=... --image-format=png`, and `--is-production=false` for tests). Use Remotion's bundled browser unless the user explicitly overrides it.
6. **Verify Remotion License eligibility and gate side effects**: confirm whether the user qualifies for `free-license` or needs a Company License; never initiate license checkouts, accept terms, install global packages, or trigger cloud `@remotion/lambda` renders without explicit user approval.

## References

- [references/upstream.md](references/upstream.md) — pinned commit coordinates, dual-tier Remotion License summary, setup channels, and sibling skill boundaries.
- [references/rule-summary.md](references/rule-summary.md) — compact clean-room summary of official Remotion authoring, caption, Studio, render, and license rules.
- [references/source.json](references/source.json) — audited SHA-256 digests and GitHub blob URLs for selected upstream files.
- [evals/evals.json](evals/evals.json) — authored routing and safety scenarios (not executed runtime benchmarks).
- [scripts/preflight.py](scripts/preflight.py) — offline tool-discovery and selected-file pin checker.
