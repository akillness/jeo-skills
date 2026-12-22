# Upstream Reference: `unitycatalog/unitycatalog` (`ontology` branch)

- **Repository**: <https://github.com/unitycatalog/unitycatalog/tree/ontology>
- **Branch / Pinned Commit**: **`ontology`** @ `b71d00c6a4ce56a24d05c8c3d056de25d1f749cf` (`2026-12-16T17:25:43Z`; diverged: 12 ahead / 128 behind `main` `3a81e22d15df9216e0aace5e1e1477ec4ebc5fb7`)
- **Version**: `0.9.0-SNAPSHOT` (`version.sbt`), Python `unitycatalog-knowledge 0.1.0.dev0` (`ai/knowledge/pyproject.toml`), targeting Unity Catalog 1.0
- **License**: `Apache-2.0` (verified in `LICENSE` and `NOTICE`; Databricks, Inc. / LF AI & Data Foundation sandbox project)

## Core Architecture & Knowledge Model

- **Stage 5 Role (Catalog Governance & Access Control)**: Stores governed definitions, table/column mappings, and synced organizational snippets inside Unity Catalog, serving agents over MCP filtered by caller permissions.
- **Two Knowledge Layers**:
  - **Pages / Typed Pages (modeled / gold)**: Curated business definitions (`DRAFT` → `PUBLISHED` by domain curators with `MODIFY`/`MANAGE`). Typed pages represent `Class`, `Property`, and `Relationship` (with cardinality) linked to tables and columns.
  - **Snippets (learned / bronze)**: Synced chunks from wikis, glossaries, or Markdown folders via Python connectors (`markdown_folder`, `csv_glossary`, or custom subclasses). Replaced per sync; promotable to draft Pages by an admin.
- **Domains**: Flat tag-backed business areas (e.g., `finance`, `marketing`, `customers`). Assets join a domain when tagged with its tag key.
- **RDF/OWL Interchange**: `uc-knowledge-import-rdf --file F [--domain D] [--dry-run] [--publish]` imports Turtle, N-Triples, RDF/XML, or JSON-LD (OWL classes/properties → typed pages, SKOS concepts → default pages). `GET /knowledge/export?format=TURTLE` exports domains and pages as Turtle/OWL. Apache Ossie and OKF support are **planned, not shipped**.

## Streamable HTTP MCP Endpoint

- URL: `http://localhost:8080/api/2.1/unity-catalog/mcp/ontology` (JSON-RPC 2.0 POST, `Authorization: Bearer <token>`).
- Five tools: `ontology_search`, `ontology_get_asset_info`, `ontology_list_domains`, `ontology_create_page` (`DRAFT` only — never publishes), and `ontology_submit_feedback` (logged, not persisted).

## Access Rules & Security Caveats

- **Experimental prototype**: APIs are evolving and unstable. Conduct a security audit before enterprise deployment or network exposure.
- **Authorization OFF by default**: Every request is permitted when authorization is disabled; always test access behavior with `./run_demo.sh up --auth`.
- **Link vs Page filtering**: Table permissions hide restricted *links* inside a Page and hide restricted Snippets from MCP search, **but do NOT hide Page body text itself** (Page visibility depends solely on domain visibility and `DRAFT`/`PUBLISHED` state). Put sensitive table-specific values only in appropriately scoped tables/snippets, not broadly visible Page bodies.
- **Admin-only surfaces**: Direct snippet reads, sources, syncs, and exports require metastore admin.
- **Sync deletion fail-safe**: Replacing a source stops without deleting anything if a sync would remove `>10` snippets AND `>75%` of that source's snippets (`server.knowledge.fail-safe-share`); override with `--force` only after manual verification.
- **Token hygiene**: Keep `UC_TOKEN` and `.data/analyst.token` out of git commits, shared MCP configs, and logs.

## Demo & Prerequisites

- Server/CLI: JDK 17+ (`17`, `21`, `25` tested), `build/sbt`.
- Python sync package (`ai/knowledge`): Python 3.11+, `uv sync --all-extras` (`httpx`, optional `duckdb`, `rdflib`, `anthropic`).
- Full interactive UI demo (`examples/knowledge-demo/run_demo.sh`): additionally requires Rust/`cargo`, `bun`, and `buf` (or pass `up --server-only` to skip Rust/Bun). Ports: server `8080`, UI bridge `8081`, web app `5173`.

## 6-Stage Ontology Lifecycle Boundaries

| Stage | Skill | Primary Responsibility |
| --- | --- | --- |
| 1. Structured extraction | `auto-ontology` | DB schemas, metadata & SQL history → Apache Ossie semantic layer |
| 2. Unstructured extraction | `ontology-anything` | Docs, Korean HWP, PDF, images, audio/video → grounded ontology + provenance |
| 3. Visual design | `ontology-playground` | Browser visual ontology designer, Fabric IQ catalogue & RDF/XML export |
| 4. KG integration | `helix-foundry` | Multi-source DB/doc workspace loaded into HelixDB + DuckDB |
| 5. Catalog governance | `unity-ontology` | Unity Catalog `ontology` branch Pages, Snippets, Domains, permissions & MCP |
| 6. Logic validation | `open-ontologies` | OWL/SHACL reasoning, blast-radius diffing, rollback & formal certificates |
