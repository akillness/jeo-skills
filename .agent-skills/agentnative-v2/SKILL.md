---
name: agentnative-v2
description: >
  Operate agentnativeinc/v2, a specialized version control and diffing system for video projects created with coding agents. Use when branching video timelines, tracking asset variations across iterations, hashing render outputs, or synchronizing prompt-driven video assets. Do not use for generic text git tracking (route to git) or video playback engines. Triggers on: agentnative, video vcs, video version control, agent video project, agentnativeinc/v2.
allowed-tools: Read Glob Grep Bash
compatibility: Git, ffmpeg, coding agents (Claude Code, Codex, Aside). Preflight runs offline in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/agentnativeinc/v2
  upstream_commit: 66a323be7a4f3afea20e4d14f3dd99b68d5aea07
  pinned_at: "2026-11-25"
---
# AgentNative v2 (`agentnativeinc/v2`)

Source-pinned operator guide for `agentnativeinc/v2` (MIT), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate agentnativeinc/v2, a specialized version control and diffing system for video projects created with coding agents. Use when branching video timelines, tracking asset variations across iterations, hashing render outputs, or synchronizing prompt-driven video assets. Do not use for generic text git tracking (route to git) or video playback engines. Triggers on: agentnative, video vcs, video version control, agent video project, agentnativeinc/v2.
- Triggers on: agentnative, video-vcs, agent-video, version-control, video-projects.
- Route out where appropriate to specialized ecosystem tools.

## Instructions

1. **Run offline preflight first** to confirm tool availability and pinned file integrity:
   ```bash
   python3 scripts/preflight.py --json
   ```

2. **Verify installation channels & environment prerequisites**:
   - Official repository: `git clone https://github.com/agentnativeinc/v2`
   - Upstream commit pin: `66a323be7a4f3afea20e4d14f3dd99b68d5aea07` (2026-11-25)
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
