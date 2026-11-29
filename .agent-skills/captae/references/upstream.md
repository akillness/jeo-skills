# Upstream Provenance: `sol1560/Captae`

- **Repository**: <https://github.com/sol1560/Captae>
- **Pinned Commit**: `aa60a59af2c083d2f1b176f7d8ef7e244a255f28` (`2026-11-28`)
- **License**: `AGPL-3.0`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/sol1560/Captae`
- Check out pinned revision: `git checkout aa60a59af2c083d2f1b176f7d8ef7e244a255f28`
- Required tools: python3, cargo, ffmpeg

## Key Architecture & Concepts

- **Core Capability**: Operate sol1560/Captae, a cross-platform local media downloader and library manager for macOS, Windows, and Linux with browser extension integration. Use when organizing video downloads, indexing local collections, converting streaming media, or configuring yt-dlp/ffmpeg backend pipelines. Do not use for general video editing (route to media-video) or cloud video hosting (route to cloud-data). Triggers on: captae, media downloader, video library, local media library, stream downloader, sol1560/captae.
- **Environment Prerequisites**: Rust / Cargo, macOS, Linux, Windows desktop, ffmpeg / yt-dlp. Preflight runs offline in Python 3.10+.
- **Verified Operator Boundaries**: Gate all write and network mutating commands with user review.

## Boundaries & Cross-Routing

- Gate full build export commands and remote asset publishing with user confirmation.
- Respect credential isolation: keep API keys in environment variables or vaults.
