---
name: aigc-paper-rewrite
description: >
  Operate vanh83ec-sys/aigc-paper-rewrite, an academic paper semantic polishing and AIGC detector score optimization toolkit for research articles. Use when identifying high-perplexity paragraphs, performing semantic restructuring to reduce automated AI detection signatures, and polishing academic prose across Chinese/English academic standards. Do not use for academic fraud or plagiarized text fabrication. Triggers on: aigc paper rewrite, paper rewrite, reduce ai detection, academic polishing, vanh83ec-sys.
allowed-tools: Read Glob Grep Bash
compatibility: Python 3.10+, NLP tokenizers, academic document parsers. Preflight runs offline in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/vanh83ec-sys/aigc-paper-rewrite
  upstream_commit: 017cdc12cbf5c80845fc88c6ebe031691bcf56b7
  pinned_at: "2026-11-24"
---
# AIGC Paper Rewrite (`vanh83ec-sys/aigc-paper-rewrite`)

Source-pinned operator guide for `vanh83ec-sys/aigc-paper-rewrite` (MIT), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate vanh83ec-sys/aigc-paper-rewrite, an academic paper semantic polishing and AIGC detector score optimization toolkit for research articles. Use when identifying high-perplexity paragraphs, performing semantic restructuring to reduce automated AI detection signatures, and polishing academic prose across Chinese/English academic standards. Do not use for academic fraud or plagiarized text fabrication. Triggers on: aigc paper rewrite, paper rewrite, reduce ai detection, academic polishing, vanh83ec-sys.
- Triggers on: aigc-detection, paper-rewrite, academic-polishing, semantic-rewriting, cnki-vip.
- Route out where appropriate to specialized ecosystem tools.

## Instructions

1. **Run offline preflight first** to confirm tool availability and pinned file integrity:
   ```bash
   python3 scripts/preflight.py --json
   ```

2. **Verify installation channels & environment prerequisites**:
   - Official repository: `git clone https://github.com/vanh83ec-sys/aigc-paper-rewrite`
   - Upstream commit pin: `017cdc12cbf5c80845fc88c6ebe031691bcf56b7` (2026-11-24)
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
