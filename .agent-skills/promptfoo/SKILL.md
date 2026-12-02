---
name: promptfoo
description: >
  Operate promptfoo/promptfoo, an industry-standard AI red teaming, vulnerability pentesting, and prompt evaluation framework. Use when testing LLM prompts, agent workflows, and RAG pipelines for prompt injection, jailbreaks, PII leakage, hallucination, or comparing model robustness across Claude, GPT, Gemini, and DeepSeek. Do not use for basic unit test assertions (route to testing). Triggers on: promptfoo, ai red teaming, prompt pentesting, prompt injection test, jailbreak eval, promptfoo eval, rag security test.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Operates alongside Claude Code, Codex, and modern AI coding agent harnesses.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/promptfoo/promptfoo
  upstream_commit: 7f3ed47c5243434d8c5b0fdcdb8a1f97a1f9bd91
  pinned_at: "2026-12-02"
---
# Promptfoo (`promptfoo/promptfoo`)

Source-pinned operator guide for `promptfoo/promptfoo` (MIT), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate promptfoo/promptfoo, an industry-standard AI red teaming, vulnerability pentesting, and prompt evaluation framework. Use when testing LLM prompts, agent workflows, and RAG pipelines for prompt injection, jailbreaks, PII leakage, hallucination, or comparing model robustness across Claude, GPT, Gemini, and DeepSeek. Do not use for basic unit test assertions (route to testing). Triggers on: promptfoo, ai red teaming, prompt pentesting, prompt injection test, jailbreak eval, promptfoo eval, rag security test.
- Triggers on: promptfoo, ai-red-teaming, prompt-injection, vulnerability-scanning, llm-eval, security, jailbreak-testing.
- Boundary: Gate all mutating system commands, network egress, and irreversible file removals with user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Verify installation channels: `npm install -g promptfoo` or `npx promptfoo@latest init`**
3. **Run declarative red-teaming evaluations via `promptfoo eval` or CI/CD pipelines**
4. **Compare LLM provider outputs against safety benchmarks and scoring plugins**
5. **Gate production automated penetration runs against external APIs with cost and rate-limit guardrails**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
