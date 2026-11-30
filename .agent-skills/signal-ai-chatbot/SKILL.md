---
name: signal-ai-chatbot
description: >
  Operate shravanxx/signal-ai-chatbot, a community-driven AI chatbot companion with feature-rich conversational responses (upstream documentation names Discord and Telegram transports). Use when deploying a community chat companion, configuring bot commands and moderation boundaries, or integrating an LLM into group chat. Do not use for unsolicited mass messaging, spam or impersonation, and do not assume native Signal transport without verifying upstream support. Triggers on: signal ai chatbot, ai chat companion, discord telegram bot, shravanxx.
allowed-tools: Read Glob Grep Bash
compatibility: Python chat bot with PowerShell 5.1+ installer on Windows. Preflight runs offline in Python 3.10+.
license: NOASSERTION
metadata:
  version: "1.0.0"
  source: https://github.com/shravanxx/signal-ai-chatbot
  upstream_commit: 7f7c3ac21987409b5d9ed527d10383d1ba100013
  pinned_at: "2026-11-30"
---
# Signal Ai Chatbot (`shravanxx/signal-ai-chatbot`)

Source-pinned operator guide for `shravanxx/signal-ai-chatbot` (license `NOASSERTION`), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate shravanxx/signal-ai-chatbot, a community-driven AI chatbot companion with feature-rich conversational responses (upstream documentation names Discord and Telegram transports). Use when deploying a community chat companion, configuring bot commands and moderation boundaries, or integrating an LLM into group chat. Do not use for unsolicited mass messaging, spam or impersonation, and do not assume native Signal transport without verifying upstream support. Triggers on: signal ai chatbot, ai chat companion, discord telegram bot, shravanxx.
- Triggers on: chatbot,community-bot,discord,telegram,conversational-ai.
- Route out where appropriate to specialized ecosystem tools.

## Instructions

1. **Run offline preflight first** to confirm tool availability and pinned file integrity:
   ```bash
   python3 scripts/preflight.py --json
   ```

2. **Verify installation channels & environment prerequisites**:
   - Official repository: `git clone https://github.com/shravanxx/signal-ai-chatbot`
   - Upstream commit pin: `7f7c3ac21987409b5d9ed527d10383d1ba100013` (2026-11-30)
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
