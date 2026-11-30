# Upstream Provenance: `es-ine/mcp`

- **Repository**: <https://github.com/es-ine/mcp>
- **Pinned Commit**: `36cba9cd601a14de1853b8f3fa6a58d87f646609` (`2026-11-30`)
- **License**: `EUPL-1.2`
- **Primary Interface**: `mcp`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/es-ine/mcp`
- Check out pinned revision: `git checkout 36cba9cd601a14de1853b8f3fa6a58d87f646609`
- Required tools: python3, pip

## Key Architecture & Concepts

- **Core Capability**: Operate es-ine/mcp, a read-only Model Context Protocol server exposing Spain's Instituto Nacional de Estadistica (INE) public JSON API to AI assistants over stdio or Streamable HTTP. Use when querying official Spanish statistics (population, economy, employment, indicators) through an MCP client or when wiring INE datasets into an agent. Do not use for unofficial scraped statistics or live market data (route to data-analysis or the relevant market skill). Triggers on: es-ine, ine mcp, spain statistics, estadistica espana, instituto nacional de estadistica, mcp stats.
- **Environment Prerequisites**: Python 3.11+, MCP stdio and Streamable HTTP transports. Preflight runs offline in Python 3.10+.
- **Verified Operator Boundaries**: Gate all write and network mutating commands with user review.
- **Audit Note**: License is EUPL-1.2 per the pinned LICENSE.md; upstream describes all tools as read-only.

## Boundaries & Cross-Routing

- Gate full build export commands and remote asset publishing with user confirmation.
- Respect credential isolation: keep API keys in environment variables or vaults.
