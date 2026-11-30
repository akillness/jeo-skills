---
name: gemini-pro-engine
description: >
  Operate idjqhs/gemini-pro-engine, a Python multimodal LLM orchestration SDK for Google Gemini with semantic tokenization and API integration helpers, installed on Windows via PowerShell. Use when building Gemini-backed multimodal pipelines, chunking long context by semantic tokens, or wiring a developer SDK into an agent workflow. Do not use for generic multi-provider routing (route to ai-api-proxy or amrouter) or production serving at scale (route to vllm). Triggers on: gemini pro engine, multimodal orchestration, semantic tokenization, gemini sdk, idjqhs.
allowed-tools: Read Glob Grep Bash
compatibility: Python SDK with PowerShell 7 installer on Windows. Preflight runs offline in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/idjqhs/gemini-pro-engine
  upstream_commit: b16a212a6310b5e6286d7f8147e1949648944355
  pinned_at: "2026-11-30"
---
# Gemini Pro Engine (`idjqhs/gemini-pro-engine`)

Source-pinned operator guide for `idjqhs/gemini-pro-engine` (license `MIT`), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate idjqhs/gemini-pro-engine, a Python multimodal LLM orchestration SDK for Google Gemini with semantic tokenization and API integration helpers, installed on Windows via PowerShell. Use when building Gemini-backed multimodal pipelines, chunking long context by semantic tokens, or wiring a developer SDK into an agent workflow. Do not use for generic multi-provider routing (route to ai-api-proxy or amrouter) or production serving at scale (route to vllm). Triggers on: gemini pro engine, multimodal orchestration, semantic tokenization, gemini sdk, idjqhs.
- Triggers on: gemini,multimodal,semantic-tokenization,sdk,python.
- Route out where appropriate to specialized ecosystem tools.

## Instructions

1. **Run offline preflight first** to confirm tool availability and pinned file integrity:
   ```bash
   python3 scripts/preflight.py --json
   ```

2. **Verify installation channels & environment prerequisites**:
   - Official repository: `git clone https://github.com/idjqhs/gemini-pro-engine`
   - Upstream commit pin: `b16a212a6310b5e6286d7f8147e1949648944355` (2026-11-30)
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
