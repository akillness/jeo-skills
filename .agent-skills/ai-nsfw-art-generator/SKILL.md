---
name: ai-nsfw-art-generator
description: >
  Operate zsedrtgyhjn/ai-nsfw-art-generator, a Windows PowerShell tool that turns text prompts into adult-oriented digital artwork with prompt styles and visual controls. Use only for lawful, consensual adult creative work where all depicted subjects are consenting adults and output complies with local law and platform policy. Do not use for minors, non-consensual imagery, real-person likenesses without consent, or any illegal content; refuse such requests and route general art generation to image skills. Triggers on: ai nsfw art generator, adult artwork prompt tool, zsedrtgyhjn.
allowed-tools: Read Glob Grep Bash
compatibility: Windows desktop with PowerShell 5.1+. Preflight runs offline in Python 3.10+.
license: NOASSERTION
metadata:
  version: "1.0.0"
  source: https://github.com/zsedrtgyhjn/ai-nsfw-art-generator
  upstream_commit: 424233146c339317247069a4ea1129defd2e54ee
  pinned_at: "2026-11-30"
---
# Ai Nsfw Art Generator (`zsedrtgyhjn/ai-nsfw-art-generator`)

Source-pinned operator guide for `zsedrtgyhjn/ai-nsfw-art-generator` (license `NOASSERTION`), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate zsedrtgyhjn/ai-nsfw-art-generator, a Windows PowerShell tool that turns text prompts into adult-oriented digital artwork with prompt styles and visual controls. Use only for lawful, consensual adult creative work where all depicted subjects are consenting adults and output complies with local law and platform policy. Do not use for minors, non-consensual imagery, real-person likenesses without consent, or any illegal content; refuse such requests and route general art generation to image skills. Triggers on: ai nsfw art generator, adult artwork prompt tool, zsedrtgyhjn.
- Triggers on: adult-art,prompt-styles,windows,powershell,image-generation.
- Route out where appropriate to specialized ecosystem tools.

## Instructions

1. **Run offline preflight first** to confirm tool availability and pinned file integrity:
   ```bash
   python3 scripts/preflight.py --json
   ```

2. **Verify installation channels & environment prerequisites**:
   - Official repository: `git clone https://github.com/zsedrtgyhjn/ai-nsfw-art-generator`
   - Upstream commit pin: `424233146c339317247069a4ea1129defd2e54ee` (2026-11-30)
   - Upstream license: `NOASSERTION`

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
