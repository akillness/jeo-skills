---
name: memochka-telegram-bot
description: >
  Operate mlksbry16-prog/memochka-telegram-bot, a personality-driven Telegram AI chat companion with persistent memory, local memes and reactions for friendly group chats. Use when deploying a memory-bearing group chat persona, configuring recall and reaction behavior, or reviewing conversation memory boundaries. Do not use for unsolicited DMs, impersonation of real people, or storing sensitive personal data without consent. Triggers on: memochka, telegram ai companion, chat bot with memory, mlksbry16.
allowed-tools: Read Glob Grep Bash
compatibility: Python Telegram bot with PowerShell 5.1+ installer on Windows. Preflight runs offline in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/mlksbry16-prog/memochka-telegram-bot
  upstream_commit: dfaf1ba9d3634fadc37d870c1c5be950b9014f82
  pinned_at: "2026-11-30"
---
# Memochka Telegram Bot (`mlksbry16-prog/memochka-telegram-bot`)

Source-pinned operator guide for `mlksbry16-prog/memochka-telegram-bot` (license `MIT`), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate mlksbry16-prog/memochka-telegram-bot, a personality-driven Telegram AI chat companion with persistent memory, local memes and reactions for friendly group chats. Use when deploying a memory-bearing group chat persona, configuring recall and reaction behavior, or reviewing conversation memory boundaries. Do not use for unsolicited DMs, impersonation of real people, or storing sensitive personal data without consent. Triggers on: memochka, telegram ai companion, chat bot with memory, mlksbry16.
- Triggers on: telegram-bot,chat-memory,persona,memes,python.
- Route out where appropriate to specialized ecosystem tools.

## Instructions

1. **Run offline preflight first** to confirm tool availability and pinned file integrity:
   ```bash
   python3 scripts/preflight.py --json
   ```

2. **Verify installation channels & environment prerequisites**:
   - Official repository: `git clone https://github.com/mlksbry16-prog/memochka-telegram-bot`
   - Upstream commit pin: `dfaf1ba9d3634fadc37d870c1c5be950b9014f82` (2026-11-30)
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
