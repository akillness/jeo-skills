# Upstream Provenance: `SenpaiSpider664/3ds-max-modeling-suite`

- **Repository**: <https://github.com/SenpaiSpider664/3ds-max-modeling-suite>
- **Pinned Commit**: `8dffa79a4850e7e35fc5cacd500ab8f24492258f` (`2026-11-30`)
- **License**: `MIT`
- **Primary Interface**: `desktop`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/SenpaiSpider664/3ds-max-modeling-suite`
- Check out pinned revision: `git checkout 8dffa79a4850e7e35fc5cacd500ab8f24492258f`
- Required tools: powershell

## Key Architecture & Concepts

- **Core Capability**: Operate SenpaiSpider664/3ds-max-modeling-suite, a Windows PowerShell toolkit pairing AI-assisted 3ds Max modeling with Arnold rendering from blockout to photoreal finish. Use for scene blockout assistance, animation helpers, render setup and artist-facing 3ds Max workflow automation. Do not use for Blender or Unity/Unreal engine work (route to blender-mcp or the Unity skills) or for general 2D image generation. Triggers on: 3ds max modeling suite, max modeling, arnold rendering, 3dsmax ai tools, SenpaiSpider664.
- **Environment Prerequisites**: Autodesk 3ds Max on Windows with PowerShell 5.1+. Preflight runs offline in Python 3.10+.
- **Verified Operator Boundaries**: Gate all write and network mutating commands with user review.
- **Audit Note**: Pinned MIT LICENSE. Requires a licensed 3ds Max installation; only operator docs are bundled here.

## Boundaries & Cross-Routing

- Gate full build export commands and remote asset publishing with user confirmation.
- Respect credential isolation: keep API keys in environment variables or vaults.
