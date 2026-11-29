# Upstream Provenance: `awslabs/codekb`

- **Repository**: <https://github.com/awslabs/codekb>
- **Pinned Commit**: `a3cebdfcd7b8378a1595299ec49017e676711f83` (`2026-11-27`)
- **License**: `Apache-2.0`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/awslabs/codekb`
- Local deployment: `docker compose -f infra/docker/docker-compose.yml up -d` or `uv run backend/src/codekb/main.py`
- MCP endpoint: `http://localhost:8000/mcp/mcp` (Streamable HTTP transport)
- Required runtimes: Python 3.10+, `uv`, Docker, Node.js (frontend)

## Key Architecture & Concepts

- **Enterprise Cross-Repository Code Understanding**: Ground autonomous agents in organizational codebases across thousands of repositories rather than requiring humans to hand-pick target repos.
- **Model Context Protocol (MCP) Integration**: Native MCP server mounted at `/mcp/mcp` offering semantic search, dependency traversal, and impact analysis tools.
- **Space-Based Access Control**: Multi-tenant spaces with role-based authorization ensuring agents only discover authorized codebases.

## Boundaries & Cross-Routing

- Gate automated multi-repo batch modifications with user review.
- Route single-file AST queries to `ast-grep` or `code-quality`; route local branch operations to `git`.
