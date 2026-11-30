---
name: ai-youtube-shorts-generator
description: >
  Operate diaaothman5/ai-youtube-shorts-generator (AI Shorts Creator), a Windows tool that turns a written idea into a styled 1080p vertical short with storyboard preview and duration/style controls. Use for drafting short-form video concepts, generating vertical clips, and reviewing a storyboard before export. Do not use for copyrighted source footage without rights, deceptive content, or long-form editing (route to creative-media/video). Triggers on: ai shorts creator, youtube shorts generator, vertical video tool, diaaothman5.
allowed-tools: Read Glob Grep Bash
compatibility: Windows desktop with PowerShell 5.1+ / PowerShell 7. Preflight runs offline in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/diaaothman5/ai-youtube-shorts-generator
  upstream_commit: 8e82d3fea7307b26bd37e5f0fb976c5e7b04a15e
  pinned_at: "2026-11-30"
---
# Ai Youtube Shorts Generator (`diaaothman5/ai-youtube-shorts-generator`)

Source-pinned operator guide for `diaaothman5/ai-youtube-shorts-generator` (license `MIT`), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate diaaothman5/ai-youtube-shorts-generator (AI Shorts Creator), a Windows tool that turns a written idea into a styled 1080p vertical short with storyboard preview and duration/style controls. Use for drafting short-form video concepts, generating vertical clips, and reviewing a storyboard before export. Do not use for copyrighted source footage without rights, deceptive content, or long-form editing (route to creative-media/video). Triggers on: ai shorts creator, youtube shorts generator, vertical video tool, diaaothman5.
- Triggers on: youtube-shorts,vertical-video,storyboard,windows,powershell.
- Route out where appropriate to specialized ecosystem tools.

## Instructions

1. **Run offline preflight first** to confirm tool availability and pinned file integrity:
   ```bash
   python3 scripts/preflight.py --json
   ```

2. **Verify installation channels & environment prerequisites**:
   - Official repository: `git clone https://github.com/diaaothman5/ai-youtube-shorts-generator`
   - Upstream commit pin: `8e82d3fea7307b26bd37e5f0fb976c5e7b04a15e` (2026-11-30)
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
