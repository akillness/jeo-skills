# Upstream Provenance: `idjqhs/gemini-pro-engine`

- **Repository**: <https://github.com/idjqhs/gemini-pro-engine>
- **Pinned Commit**: `b16a212a6310b5e6286d7f8147e1949648944355` (`2026-11-30`)
- **License**: `MIT`
- **Primary Interface**: `library`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/idjqhs/gemini-pro-engine`
- Check out pinned revision: `git checkout b16a212a6310b5e6286d7f8147e1949648944355`
- Required tools: python3, powershell

## Key Architecture & Concepts

- **Core Capability**: Operate idjqhs/gemini-pro-engine, a Python multimodal LLM orchestration SDK for Google Gemini with semantic tokenization and API integration helpers, installed on Windows via PowerShell. Use when building Gemini-backed multimodal pipelines, chunking long context by semantic tokens, or wiring a developer SDK into an agent workflow. Do not use for generic multi-provider routing (route to ai-api-proxy or amrouter) or production serving at scale (route to vllm). Triggers on: gemini pro engine, multimodal orchestration, semantic tokenization, gemini sdk, idjqhs.
- **Environment Prerequisites**: Python SDK with PowerShell 7 installer on Windows. Preflight runs offline in Python 3.10+.
- **Verified Operator Boundaries**: Gate all write and network mutating commands with user review.
- **Audit Note**: Pinned LICENSE is MIT; the README badge claims Apache-2.0. The LICENSE file is treated as authoritative; verify before redistribution.

## Boundaries & Cross-Routing

- Gate full build export commands and remote asset publishing with user confirmation.
- Respect credential isolation: keep API keys in environment variables or vaults.
