---
name: pokerwise-ai-trainer
description: >
  Operate Clasponpierce/pokerwise-ai-trainer (Riverwise), a free local AI poker coach for Windows, macOS and Linux that answers questions about your own hand histories offline after a session. Use for post-session hand-history review, leak identification by position (for example why you lose from the small blind), and per-100-hand loss breakdowns with a local model. Do not use for real-money gambling advice, guaranteed-profit claims, or general statistics work (route to data-analysis). Triggers on: pokerwise, riverwise, ai poker coach, poker hand history analyzer, small blind leaks, Clasponpierce.
allowed-tools: Read Glob Grep Bash
compatibility: Node.js / npm, Windows, macOS and Linux desktop. Preflight runs offline in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/Clasponpierce/pokerwise-ai-trainer
  upstream_commit: 5ae581a85551642328a30d7f53decb695f6c2258
  pinned_at: "2026-11-30"
---
# Pokerwise Ai Trainer (`Clasponpierce/pokerwise-ai-trainer`)

Source-pinned operator guide for `Clasponpierce/pokerwise-ai-trainer` (license `MIT`), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate Clasponpierce/pokerwise-ai-trainer (Riverwise), a free local AI poker coach for Windows, macOS and Linux that answers questions about your own hand histories offline after a session. Use for post-session hand-history review, leak identification by position (for example why you lose from the small blind), and per-100-hand loss breakdowns with a local model. Do not use for real-money gambling advice, guaranteed-profit claims, or general statistics work (route to data-analysis). Triggers on: pokerwise, riverwise, ai poker coach, poker hand history analyzer, small blind leaks, Clasponpierce.
- Triggers on: riverwise,poker-coach,hand-history,local-llm,desktop-app.
- Route out where appropriate to specialized ecosystem tools.

## Instructions

1. **Run offline preflight first** to confirm tool availability and pinned file integrity:
   ```bash
   python3 scripts/preflight.py --json
   ```

2. **Verify installation channels & environment prerequisites**:
   - Official repository: `git clone https://github.com/Clasponpierce/pokerwise-ai-trainer`
   - Upstream commit pin: `5ae581a85551642328a30d7f53decb695f6c2258` (2026-11-30)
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
