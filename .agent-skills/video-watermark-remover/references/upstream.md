# Upstream Provenance: `xuliang2024/video-watermark-remover`

- **Repository**: <https://github.com/xuliang2024/video-watermark-remover>
- **Pinned Commit**: `ff80d518c175d92fe1e600b0d38645776eab61a5` (`2026-11-27`)
- **License**: `Apache-2.0`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/xuliang2024/video-watermark-remover`
- Check out pinned revision: `git checkout ff80d518c175d92fe1e600b0d38645776eab61a5`
- Required tools: python3, ffmpeg

## Key Architecture & Concepts

- **Core Capability**: Operate xuliang2024/video-watermark-remover, an AI-powered video watermark and hardcoded subtitle removal pipeline using spatial-temporal inpainting models and FFmpeg. Use when erasing fixed or floating logos, removing burned-in subtitles, or cleaning video backgrounds. Do not use for copyright infringement or illicit asset scrubbing. Triggers on: video watermark remover, subtitle remover, watermark inpainting, clean video logo, xuliang2024.
- **Environment Prerequisites**: Python 3.10+, PyTorch, OpenCV, FFmpeg. Preflight runs offline in Python 3.10+.
- **Verified Operator Boundaries**: Gate all write and network mutating commands with user review.

## Boundaries & Cross-Routing

- Gate full build export commands and remote asset publishing with user confirmation.
- Respect credential isolation: keep API keys in environment variables or vaults.
