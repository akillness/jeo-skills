# Upstream Provenance: `Root0ne/gguf-radar`

- **Repository**: <https://github.com/Root0ne/gguf-radar>
- **Pinned Commit**: `4e10c418dd70c9d9b483af513930f3e6f7c20a8a` (`2026-11-28`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/Root0ne/gguf-radar`
- Check out pinned revision: `git checkout 4e10c418dd70c9d9b483af513930f3e6f7c20a8a`
- Required tools: python3

## Key Architecture & Concepts

- **Core Capability**: Operate Root0ne/gguf-radar, a static analyzer and security auditing tool for GGUF model files that inspects metadata, chat templates, and tensor layouts for hidden malware, payload injections, and poisoned system prompts without loading model weights into memory. Use when vetting downloaded GGUF weights, auditing HuggingFace model artifacts, or validating Jinja chat templates. Do not use for runtime inference (route to ollama or llama.cpp). Triggers on: gguf-radar, gguf security, poisoned chat template, model malware check, Root0ne/gguf-radar.
- **Environment Prerequisites**: Python 3.10+, GGUF binary format specifications. Preflight runs offline in Python 3.10+.
- **Verified Operator Boundaries**: Gate all write and network mutating commands with user review.

## Boundaries & Cross-Routing

- Gate full build export commands and remote asset publishing with user confirmation.
- Respect credential isolation: keep API keys in environment variables or vaults.
