---
name: gguf-radar
description: >
  Operate Root0ne/gguf-radar, a static analyzer and security auditing tool for GGUF model files that inspects metadata, chat templates, and tensor layouts for hidden malware, payload injections, and poisoned system prompts without loading model weights into memory. Use when vetting downloaded GGUF weights, auditing HuggingFace model artifacts, or validating Jinja chat templates. Do not use for runtime inference (route to ollama or llama.cpp). Triggers on: gguf-radar, gguf security, poisoned chat template, model malware check, Root0ne/gguf-radar.
allowed-tools: Read Glob Grep Bash
compatibility: Python 3.10+, GGUF binary format specifications. Preflight runs offline in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/Root0ne/gguf-radar
  upstream_commit: 4e10c418dd70c9d9b483af513930f3e6f7c20a8a
  pinned_at: "2026-11-28"
---
# GGUF-Radar (`Root0ne/gguf-radar`)

Source-pinned operator guide for `Root0ne/gguf-radar` (MIT), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate Root0ne/gguf-radar, a static analyzer and security auditing tool for GGUF model files that inspects metadata, chat templates, and tensor layouts for hidden malware, payload injections, and poisoned system prompts without loading model weights into memory. Use when vetting downloaded GGUF weights, auditing HuggingFace model artifacts, or validating Jinja chat templates. Do not use for runtime inference (route to ollama or llama.cpp). Triggers on: gguf-radar, gguf security, poisoned chat template, model malware check, Root0ne/gguf-radar.
- Triggers on: gguf, model-security, malware-detection, chat-template-audit, llm-supply-chain.
- Route out where appropriate to specialized ecosystem tools.

## Instructions

1. **Run offline preflight first** to confirm tool availability and pinned file integrity:
   ```bash
   python3 scripts/preflight.py --json
   ```

2. **Verify installation channels & environment prerequisites**:
   - Official repository: `git clone https://github.com/Root0ne/gguf-radar`
   - Upstream commit pin: `4e10c418dd70c9d9b483af513930f3e6f7c20a8a` (2026-11-28)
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
