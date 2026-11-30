---
name: 3ds-max-modeling-suite
description: >
  Operate SenpaiSpider664/3ds-max-modeling-suite, a Windows PowerShell toolkit pairing AI-assisted 3ds Max modeling with Arnold rendering from blockout to photoreal finish. Use for scene blockout assistance, animation helpers, render setup and artist-facing 3ds Max workflow automation. Do not use for Blender or Unity/Unreal engine work (route to blender-mcp or the Unity skills) or for general 2D image generation. Triggers on: 3ds max modeling suite, max modeling, arnold rendering, 3dsmax ai tools, SenpaiSpider664.
allowed-tools: Read Glob Grep Bash
compatibility: Autodesk 3ds Max on Windows with PowerShell 5.1+. Preflight runs offline in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/SenpaiSpider664/3ds-max-modeling-suite
  upstream_commit: 8dffa79a4850e7e35fc5cacd500ab8f24492258f
  pinned_at: "2026-11-30"
---
# 3Ds Max Modeling Suite (`SenpaiSpider664/3ds-max-modeling-suite`)

Source-pinned operator guide for `SenpaiSpider664/3ds-max-modeling-suite` (license `MIT`), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate SenpaiSpider664/3ds-max-modeling-suite, a Windows PowerShell toolkit pairing AI-assisted 3ds Max modeling with Arnold rendering from blockout to photoreal finish. Use for scene blockout assistance, animation helpers, render setup and artist-facing 3ds Max workflow automation. Do not use for Blender or Unity/Unreal engine work (route to blender-mcp or the Unity skills) or for general 2D image generation. Triggers on: 3ds max modeling suite, max modeling, arnold rendering, 3dsmax ai tools, SenpaiSpider664.
- Triggers on: 3ds-max,arnold-render,modeling,animation,windows.
- Route out where appropriate to specialized ecosystem tools.

## Instructions

1. **Run offline preflight first** to confirm tool availability and pinned file integrity:
   ```bash
   python3 scripts/preflight.py --json
   ```

2. **Verify installation channels & environment prerequisites**:
   - Official repository: `git clone https://github.com/SenpaiSpider664/3ds-max-modeling-suite`
   - Upstream commit pin: `8dffa79a4850e7e35fc5cacd500ab8f24492258f` (2026-11-30)
   - Upstream license: `MIT`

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
