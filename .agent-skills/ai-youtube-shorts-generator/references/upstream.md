# Upstream Provenance: `diaaothman5/ai-youtube-shorts-generator`

- **Repository**: <https://github.com/diaaothman5/ai-youtube-shorts-generator>
- **Pinned Commit**: `8e82d3fea7307b26bd37e5f0fb976c5e7b04a15e` (`2026-11-30`)
- **License**: `MIT`
- **Primary Interface**: `desktop`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/diaaothman5/ai-youtube-shorts-generator`
- Check out pinned revision: `git checkout 8e82d3fea7307b26bd37e5f0fb976c5e7b04a15e`
- Required tools: powershell

## Key Architecture & Concepts

- **Core Capability**: Operate diaaothman5/ai-youtube-shorts-generator (AI Shorts Creator), a Windows tool that turns a written idea into a styled 1080p vertical short with storyboard preview and duration/style controls. Use for drafting short-form video concepts, generating vertical clips, and reviewing a storyboard before export. Do not use for copyrighted source footage without rights, deceptive content, or long-form editing (route to creative-media/video). Triggers on: ai shorts creator, youtube shorts generator, vertical video tool, diaaothman5.
- **Environment Prerequisites**: Windows desktop with PowerShell 5.1+ / PowerShell 7. Preflight runs offline in Python 3.10+.
- **Verified Operator Boundaries**: Gate all write and network mutating commands with user review.
- **Audit Note**: Pinned MIT LICENSE. Windows/PowerShell toolchain; no upstream binaries are vendored.

## Boundaries & Cross-Routing

- Gate full build export commands and remote asset publishing with user confirmation.
- Respect credential isolation: keep API keys in environment variables or vaults.
