# Upstream Provenance: `promptfoo/promptfoo`

- **Repository**: <https://github.com/promptfoo/promptfoo>
- **Pinned Commit**: `7f3ed47c5243434d8c5b0fdcdb8a1f97a1f9bd91` (`2026-12-02`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/promptfoo/promptfoo`
- Supported runtimes: node, npm
- Primary target: Claude Code, Codex, and MCP agent environments

## Key Architecture & Concepts

- **Focus**: Operate promptfoo/promptfoo, an industry-standard AI red teaming, vulnerability pentesting, and prompt evaluation framework. Use when testing LLM prompts, agent workflows, and RAG pipelines for prompt injection, jailbreaks, PII leakage, hallucination, or comparing model robustness across Claude, GPT, Gemini, and DeepSeek. Do not use for basic unit test assertions (route to testing). Triggers on: promptfoo, ai red teaming, prompt pentesting, prompt injection test, jailbreak eval, promptfoo eval, rag security test.
- **Safe Operation**: Verified offline preflight validation with SHA-256 integrity audits.
- **Boundaries**: Strictly gate external network execution, privilege escalation, or destructive deletion.
