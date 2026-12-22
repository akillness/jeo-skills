# Upstream Reference: `gogoymh/ontology-anything`

- **Repository**: <https://github.com/gogoymh/ontology-anything>
- **Branch / Pinned Commit**: `main` @ `70ed464b4562df8495e65836a2cafdcfa81c1747` (`2026-12-22T02:01:29Z`)
- **Version**: `0.1.0` (`Cargo.toml`, Rust 2021 workspace with `oa-convert`, `oa-charset`, `oa-names`)
- **License**: `Apache-2.0` (verified in `LICENSE`; README notes Hancom Inc. public HWP specification reference)

## Core Architecture & Capabilities

- **Stage 2 Role (Unstructured & Multimodal Extraction)**: Converts documents, spreadsheets, Korean HWP/HWPX files (with CP949/UTF-16/legacy encoding scoring), emails, archives (including nested attachments), SQLite/SQL dumps, source code, chat exports, images, audio, and video into schema-grounded entities and relations with exact quote/page/slide/cell/line/timestamp provenance.
- **Zero-LLM Fast Path**: Tables, structured records, code, chats, logs, calendars, and media tags parse directly in Rust with `--offline` and zero model calls; prose and media route to a configured LLM.
- **Evidence Grounding & `held`**: Rust verifies every extracted quote against the cited source. Unbacked or schema-violating facts are placed in `held` with reasons rather than emitted silently.
- **Schema Inputs (`--schema`)**: YAML/JSON, plain English sentences, LinkML, JSON Schema, GraphQL SDL, SQL DDL, OWL, SHACL, OBO Foundry, Neo4j OGS, auto-ontology-mcp/Meta Ontology Lean exports, and `ohi:` catalog references. Modes: `strict`, `hybrid`, `auto`, `open`.
- **Output Formats (`-f`)**: `property_graph` (default), `json_ld`, `turtle` (with SHACL), `neo4j_csv` (+ `schema.ogs.json`), `graphml`, `mermaid`, and `auto_ontology_mcp`. `--loss-report` quantifies provenance retained per format.
- **Pluggable Pipeline**: 17 built-in extraction strategies (`grounded_v17` default, `grounded_v2`–`v16`, `map_reduce_v1`), built-in verifiers (`exact`, `fuzzy`, `off`), and custom subprocess plugins over JSON stdin/stdout.
- **Part of the Ontology Trilogy**: Chapter I (`ontology-anything` extracts) alongside `meta-ontology-lean` (II) and `auto-ontology-mcp` (III).

## Install & Service Flows (Gated)

- Rust CLI: `cargo install --git https://github.com/gogoymh/ontology-anything` (or release binary); check environment with `ontology-anything doctor`.
- Docker image (`debian:bookworm-slim`, includes `ffmpeg`, non-root user `ontology` uid `10001`): `docker build -t ontology-anything .`
- Server mode: `ontology-anything serve` (HTTP `:8080`, gRPC `:50051`; configured via `ONTOLOGY_CONFIG`).
- Local models: `--base-url http://localhost:11434/v1 --model <name>` (`openai_compatible`) or native `[[providers]]` `kind = "ollama"` (supports `num_ctx`, `keep_alive`, `think`, and optional local decision model).

## Security, Privacy & Audit Caveats

- **Early release (`0.1.0`)**: Perform a formal security audit before deploying over untrusted or regulated data.
- **Default network exposure**: `config.example.toml` binds `http_addr = "0.0.0.0:8080"` and `grpc_addr = "0.0.0.0:50051"` with no built-in auth. Bind to `127.0.0.1` for local use or terminate auth/TLS at a reverse proxy.
- **Untrusted parsers & plugin execution**: Parsing untrusted Office/PDF/HWP/archive bundles or running custom `--strategy`/`--verifier` scripts carries attack-surface risk; review scripts and keep `sync_max_bytes` / `async_max_bytes` / concurrency caps configured.
- **Cloud data egress**: `OPENROUTER_API_KEY` sends extracted content to OpenRouter by default; switch to `--offline` or a local `ollama`/`openai_compatible` endpoint for confidential corpora.
- **Skill installer side effect**: Do not run `ontology-anything skill install` without explicit approval, as it writes to `~/.agents/skills/` and detected agent directories.

## 6-Stage Ontology Lifecycle Boundaries

| Stage | Skill | Primary Responsibility |
| --- | --- | --- |
| 1. Structured extraction | `auto-ontology` | DB schemas, metadata & SQL history → Apache Ossie semantic layer |
| 2. Unstructured extraction | `ontology-anything` | Docs, Korean HWP, PDF, images, audio/video → grounded ontology + provenance |
| 3. Visual design | `ontology-playground` | Browser visual ontology designer, Fabric IQ catalogue & RDF/XML export |
| 4. KG integration | `helix-foundry` | Multi-source DB/doc workspace loaded into HelixDB + DuckDB |
| 5. Catalog governance | `unity-ontology` | Unity Catalog `ontology` branch Pages, Snippets, Domains, permissions & MCP |
| 6. Logic validation | `open-ontologies` | OWL/SHACL reasoning, blast-radius diffing, rollback & formal certificates |
