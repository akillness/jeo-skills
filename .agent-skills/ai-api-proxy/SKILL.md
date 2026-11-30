---
name: ai-api-proxy
description: >
  Operate MathewJames044/ai-api-proxy, a Windows desktop utility that consolidates requests to multiple AI model providers behind one standardized OpenAI-compatible endpoint with routing and provider configuration. Use when unifying multi-provider model requests on Windows, testing provider failover, or inspecting routed request/response logs. Do not use for production multi-cloud gateway deployment or Kubernetes LLM routing (route to amrouter or cloud-data). Triggers on: ai-api-proxy, multi-model router, unified ai endpoint, powershell ai proxy, MathewJames044.
allowed-tools: Read Glob Grep Bash
compatibility: Windows desktop with PowerShell 5.1+ / PowerShell Core. Preflight runs offline in Python 3.10+.
license: NOASSERTION
metadata:
  version: "1.0.0"
  source: https://github.com/MathewJames044/ai-api-proxy
  upstream_commit: d02637affd03b44ac955f071ac8dfc2240405cda
  pinned_at: "2026-11-30"
---
# Ai Api Proxy (`MathewJames044/ai-api-proxy`)

Source-pinned operator guide for `MathewJames044/ai-api-proxy` (license `NOASSERTION`), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate MathewJames044/ai-api-proxy, a Windows desktop utility that consolidates requests to multiple AI model providers behind one standardized OpenAI-compatible endpoint with routing and provider configuration. Use when unifying multi-provider model requests on Windows, testing provider failover, or inspecting routed request/response logs. Do not use for production multi-cloud gateway deployment or Kubernetes LLM routing (route to amrouter or cloud-data). Triggers on: ai-api-proxy, multi-model router, unified ai endpoint, powershell ai proxy, MathewJames044.
- Triggers on: ai-proxy,multi-model,openai-compatible,windows,powershell.
- Route out where appropriate to specialized ecosystem tools.

## Instructions

1. **Run offline preflight first** to confirm tool availability and pinned file integrity:
   ```bash
   python3 scripts/preflight.py --json
   ```

2. **Verify installation channels & environment prerequisites**:
   - Official repository: `git clone https://github.com/MathewJames044/ai-api-proxy`
   - Upstream commit pin: `d02637affd03b44ac955f071ac8dfc2240405cda` (2026-11-30)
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
