---
name: captae
description: >
  Operate sol1560/Captae, a cross-platform local media downloader and library manager for macOS, Windows, and Linux with browser extension integration. Use when organizing video downloads, indexing local collections, converting streaming media, or configuring yt-dlp/ffmpeg backend pipelines. Do not use for general video editing (route to media-video) or cloud video hosting (route to cloud-data). Triggers on: captae, media downloader, video library, local media library, stream downloader, sol1560/captae.
allowed-tools: Read Glob Grep Bash
compatibility: Rust / Cargo, macOS, Linux, Windows desktop, ffmpeg / yt-dlp. Preflight runs offline in Python 3.10+.
license: AGPL-3.0
metadata:
  version: "1.0.0"
  source: https://github.com/sol1560/Captae
  upstream_commit: aa60a59af2c083d2f1b176f7d8ef7e244a255f28
  pinned_at: "2026-11-28"
---
# Captae (`sol1560/Captae`)

Source-pinned operator guide for `sol1560/Captae` (AGPL-3.0), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate sol1560/Captae, a cross-platform local media downloader and library manager for macOS, Windows, and Linux with browser extension integration. Use when organizing video downloads, indexing local collections, converting streaming media, or configuring yt-dlp/ffmpeg backend pipelines. Do not use for general video editing (route to media-video) or cloud video hosting (route to cloud-data). Triggers on: captae, media downloader, video library, local media library, stream downloader, sol1560/captae.
- Triggers on: captae, media-downloader, video-library, desktop-app, yt-dlp, ffmpeg.
- Route out where appropriate to specialized ecosystem tools.

## Instructions

1. **Run offline preflight first** to confirm tool availability and pinned file integrity:
   ```bash
   python3 scripts/preflight.py --json
   ```

2. **Verify installation channels & environment prerequisites**:
   - Official repository: `git clone https://github.com/sol1560/Captae`
   - Upstream commit pin: `aa60a59af2c083d2f1b176f7d8ef7e244a255f28` (2026-11-28)
   - Upstream license: `AGPL-3.0`

3. **Execute verified workflows & operations**:
   - Follow verified operator patterns documented in [references/upstream.md](references/upstream.md).
   - Maintain strict boundaries: verify sensitive mutations, respect credential boundaries, and isolate production environments.

4. **Gate sensitive mutating operations & respect boundaries**:
   - Gate mutating and external API publishing actions with explicit confirmation.
   - Never expose API tokens, credentials, or private data across unauthenticated endpoints.

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
