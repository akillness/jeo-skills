---
name: es-ine-mcp
description: >
  Operate es-ine/mcp, a read-only Model Context Protocol server exposing Spain's Instituto Nacional de Estadistica (INE) public JSON API to AI assistants over stdio or Streamable HTTP. Use when querying official Spanish statistics (population, economy, employment, indicators) through an MCP client or when wiring INE datasets into an agent. Do not use for unofficial scraped statistics or live market data (route to data-analysis or the relevant market skill). Triggers on: es-ine, ine mcp, spain statistics, estadistica espana, instituto nacional de estadistica, mcp stats.
allowed-tools: Read Glob Grep Bash
compatibility: Python 3.11+, MCP stdio and Streamable HTTP transports. Preflight runs offline in Python 3.10+.
license: EUPL-1.2
metadata:
  version: "1.0.0"
  source: https://github.com/es-ine/mcp
  upstream_commit: 36cba9cd601a14de1853b8f3fa6a58d87f646609
  pinned_at: "2026-11-30"
---
# Es Ine Mcp (`es-ine/mcp`)

Source-pinned operator guide for `es-ine/mcp` (license `EUPL-1.2`), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate es-ine/mcp, a read-only Model Context Protocol server exposing Spain's Instituto Nacional de Estadistica (INE) public JSON API to AI assistants over stdio or Streamable HTTP. Use when querying official Spanish statistics (population, economy, employment, indicators) through an MCP client or when wiring INE datasets into an agent. Do not use for unofficial scraped statistics or live market data (route to data-analysis or the relevant market skill). Triggers on: es-ine, ine mcp, spain statistics, estadistica espana, instituto nacional de estadistica, mcp stats.
- Triggers on: ine,spain-statistics,mcp-server,read-only,python.
- Route out where appropriate to specialized ecosystem tools.

## Instructions

1. **Run offline preflight first** to confirm tool availability and pinned file integrity:
   ```bash
   python3 scripts/preflight.py --json
   ```

2. **Verify installation channels & environment prerequisites**:
   - Official repository: `git clone https://github.com/es-ine/mcp`
   - Upstream commit pin: `36cba9cd601a14de1853b8f3fa6a58d87f646609` (2026-11-30)
   - Upstream license: `EUPL-1.2`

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
