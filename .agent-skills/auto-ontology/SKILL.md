---
name: auto-ontology
description: >
  Operate NVIDIA/auto-ontology (Apache-2.0), NVIDIA's Python framework for drafting, reconciling, and serving semantic graph-based ontologies over enterprise schemas, metadata, and query history via MCP, CLI, API, and Apache Ossie for deterministic text-to-SQL and grounded agentic analytics (#1 BEAVER / BIRD-Interact). Use when drafting business-metric ontologies, wiring Auto Ontology MCP/CLI/Docker/Helm deployments, or grounding text-to-SQL metrics across systems. Do not use for standalone RDF/OWL SHACL validation (route to open-ontologies) or single-file .rete SPARQL archives (route to rete). Triggers on: auto-ontology, nvidia auto ontology, apache ossie, deterministic text-to-sql ontology, enterprise semantic layer.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream is a Python/uv framework with Docker Compose, Helm, MCP server, CLI, and Apache Ossie portability.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/NVIDIA/auto-ontology
  upstream_commit: 48dd4938aacaa8d8a80b87399cb5247abed94058
  pinned_at: "2026-12-17"
---
# Auto Ontology (`NVIDIA/auto-ontology`)

Source-pinned operator guide for `NVIDIA/auto-ontology` (`Apache-2.0`), providing verified workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate NVIDIA/auto-ontology (Apache-2.0), NVIDIA's Python framework for drafting, reconciling, and serving semantic graph-based ontologies over enterprise schemas, metadata, and query history via MCP, CLI, API, and Apache Ossie for deterministic text-to-SQL and grounded agentic analytics (#1 BEAVER / BIRD-Interact). Use when drafting business-metric ontologies, wiring Auto Ontology MCP/CLI/Docker/Helm deployments, or grounding text-to-SQL metrics across systems. Do not use for standalone RDF/OWL SHACL validation (route to open-ontologies) or single-file .rete SPARQL archives (route to rete). Triggers on: auto-ontology, nvidia auto ontology, apache ossie, deterministic text-to-sql ontology, enterprise semantic layer.
- **License & Boundary**: `Apache-2.0`; keep zero upstream Python/frontend/Docker/Helm code vendored in `jeo-skills`. Auto-generated ontologies are first drafts requiring domain-expert certification before trusting finance/KPI metrics; gate repo clones, Docker/Helm launches, DB schema connections, and MCP config writes with explicit user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Inspect host readiness (`python3`, `uv`, `docker`, `git`) and review `DEPLOYMENT.md` / `docker-compose.yml` / `helm/` before standing up services**
3. **Start from read-only schema, metadata, and query-history ingestion to draft the initial Apache Ossie ontology rather than pointing at production write credentials**
4. **Require domain-expert review and certification of business metric definitions (e.g., revenue recognition, joins, calculation rules) before wiring agents to the MCP/CLI/API endpoint**
5. **Keep credentials in local `.env` (per `.env.example`, never committed) and avoid exposing unauthenticated API/MCP endpoints beyond localhost or approved private networks**
6. **Gate `git clone`, `uv sync`, `docker compose up`, Helm deployments, database connections, and agent MCP registration with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
