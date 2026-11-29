# Upstream Provenance: `agentnativeinc/v2`

- **Repository**: <https://github.com/agentnativeinc/v2>
- **Pinned Commit**: `66a323be7a4f3afea20e4d14f3dd99b68d5aea07` (`2026-11-25`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/agentnativeinc/v2`
- Check out pinned revision: `git checkout 66a323be7a4f3afea20e4d14f3dd99b68d5aea07`
- Required tools: python3, git, ffmpeg

## Key Architecture & Concepts

- **Core Capability**: Operate agentnativeinc/v2, a specialized version control and diffing system for video projects created with coding agents. Use when branching video timelines, tracking asset variations across iterations, hashing render outputs, or synchronizing prompt-driven video assets. Do not use for generic text git tracking (route to git) or video playback engines. Triggers on: agentnative, video vcs, video version control, agent video project, agentnativeinc/v2.
- **Environment Prerequisites**: Git, ffmpeg, coding agents (Claude Code, Codex, Aside). Preflight runs offline in Python 3.10+.
- **Verified Operator Boundaries**: Gate all write and network mutating commands with user review.

## Boundaries & Cross-Routing

- Gate full build export commands and remote asset publishing with user confirmation.
- Respect credential isolation: keep API keys in environment variables or vaults.
