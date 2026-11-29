---
name: codekb
description: >
  Operate awslabs/codekb, an enterprise cross-repository code understanding and autonomous software factory platform by AWS Labs. Use when discovering relevant repositories for a task, performing architectural impact analysis, tracing cross-service dependency graphs, or connecting LLM coding agents via Model Context Protocol (MCP Streamable HTTP /mcp/mcp). Do not use for single-file syntax linting (route to code-quality) or basic grep search. Triggers on: codekb, code understanding, cross repository search, aws codekb, awslabs/codekb, enterprise code graph, autonomous software factory.
allowed-tools: Read Glob Grep Bash
compatibility: Python 3.10+, Docker / AWS ECS / local backend, Model Context Protocol (MCP) Streamable HTTP endpoint. Preflight runs offline in Python 3.10+.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/awslabs/codekb
  upstream_commit: a3cebdfcd7b8378a1595299ec49017e676711f83
  pinned_at: "2026-11-27"
---
# CodeKB (`awslabs/codekb`)

Source-pinned operator guide for `awslabs/codekb` (Apache-2.0), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate awslabs/codekb for enterprise-scale cross-repository code understanding, semantic discovery, and autonomous agent grounding.
- Automatically identify affected repositories for brownfield feature development, refactoring, and dependency impact analysis.
- Connect coding agents (Claude Code, Codex, Aside) via CodeKB's Model Context Protocol (MCP) Streamable HTTP transport at `/mcp/mcp`.
- Triggers on: codekb, code understanding, cross repository search, aws codekb, awslabs/codekb, enterprise code graph, autonomous software factory.
- Cross-routing boundaries: route out to `code-quality` for single-file syntax linting or `git` for workspace branch checkout.

## Instructions

1. **Run offline preflight first** to confirm tool availability and pinned file integrity:
   ```bash
   python3 scripts/preflight.py --json
   ```

2. **Verify installation channels & environment prerequisites**:
   - Official repository: `git clone https://github.com/awslabs/codekb`
   - Backend requirements: Python 3.10+, `uv` package manager, Docker / AWS ECS infrastructure.
   - MCP transport: Streamable HTTP mounted at `http://<host>:8000/mcp/mcp` (or AWS deployment endpoint).

3. **Execute verified agent workflows**:
   - **Semantic Component Discovery**: Invoke `get_component_from_description` over MCP to pinpoint relevant services without manually scanning hundreds of repositories.
   - **Cross-Service Dependency Mapping**: Query upstream and downstream consumers using `get_dependencies` and `get_dependents`.
   - **Agent Grounding**: Ground prompt context in actual component contracts before initiating cross-repository refactors.
   - **OAuth / Space Authorization**: Respect enterprise sign-in; authenticate via browser localhost callback when deployed with authentication enabled.

4. **Gate sensitive mutating operations & respect boundaries**:
   - Gate mass multi-repository branch creation and pull request submission with explicit user confirmation.
   - Respect repository access boundaries and private space permissions configured in CodeKB.

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
