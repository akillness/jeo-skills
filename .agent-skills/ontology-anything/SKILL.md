---
name: ontology-anything
description: >
  Operate gogoymh/ontology-anything (v0.1.0, Apache-2.0), the stateless Rust CLI, HTTP, and gRPC
  engine that extracts schema-grounded entities and relations with quote/page/cell/timestamp
  provenance from unstructured and multimodal files (PDF, Office, Korean HWP/HWPX, emails,
  archives, tables, code, chats, images, audio, video). Use when extracting ontologies from messy
  documents or media, running zero-LLM --offline table/code parsing, quarantining unsupported
  facts in held, or exporting property_graph, JSON-LD, Turtle, Neo4j OGS, GraphML, Mermaid, or
  auto_ontology_mcp outputs. Differentiate from auto-ontology (structured DB schemas),
  ontology-playground (visual browser editor), helix-foundry (multi-source KG workspace),
  unity-ontology (catalog governance), and open-ontologies (OWL/SHACL logic validation).
  Triggers on: ontology-anything, HWP ontology extraction, multimodal provenance extraction,
  gogoymh/ontology-anything.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream is a Rust 2021 binary (cargo install or Docker) requiring ffmpeg for video processing; structured inputs run with --offline and zero LLM calls.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/gogoymh/ontology-anything
  upstream_commit: 70ed464b4562df8495e65836a2cafdcfa81c1747
  pinned_at: "2026-12-22"
---

# Ontology Anything (`gogoymh/ontology-anything`)

Source-pinned operator guide for `gogoymh/ontology-anything` (`v0.1.0`, `Apache-2.0`, commit `70ed464b4562df8495e65836a2cafdcfa81c1747`). Stage 2 of the 6-stage ontology lifecycle: unstructured and multimodal document extraction with exact source grounding. Zero upstream source code is vendored in `jeo-skills`.

## When to use this skill

- Extract schema-grounded entities, relations, and lineage from unstructured or multimodal inputs: PDF, Office, Korean HWP/HWPX (with CP949 and legacy encoding detection), emails, archives, tables, SQLite/SQL dumps, source code, chat exports, images, audio, and video.
- Run deterministic zero-LLM `--offline` extraction for tables, nested JSON/YAML/XML, code, chats, logs, and calendars, or connect local Ollama/vLLM/LM Studio (`--base-url` / `--provider`) before considering hosted OpenRouter.
- Emit `property_graph` (default), `json_ld`, `turtle` (with SHACL), `neo4j_csv` (+ `schema.ogs.json`), `graphml`, `mermaid`, or `auto_ontology_mcp` while keeping ungrounded or schema-violating facts in `held`.
- **6-Stage Ontology Routing**:
  - Stage 1 (structured DB schemas / SQL history): `auto-ontology`
  - Stage 2 (unstructured / Korean HWP / multimodal docs with provenance): **`ontology-anything`** (this skill)
  - Stage 3 (browser visual design & RDF/XML export): `ontology-playground` (or Streamlit OWL/SKOS `orionbelt-ontology-builder`)
  - Stage 4 (multi-source DB/doc KG integration): `helix-foundry` (or Python pipeline `semantica`)
  - Stage 5 (catalog governance, permissions & definitions): `unity-ontology`
  - Stage 6 (OWL/SHACL logic validation, diffs & proofs): `open-ontologies` (or immutable `.rete` archives via `rete`)
- **License & Security Caveats**: `Apache-2.0` (verified in `LICENSE`; README includes the Hancom HWP public reference spec notice). Early `0.1.0` engine handling untrusted documents, HWP/Office/archive parsers, URL fetches, and custom `--strategy`/`--verifier` scripts. Default `config.example.toml` binds `0.0.0.0:8080` (HTTP) and `0.0.0.0:50051` (gRPC) without authentication. Complete a security audit before production exposure.

## Instructions

1. **Run offline preflight first**: `python3 scripts/preflight.py --json` (discovers `cargo`, `rustc`, `ffmpeg`, `docker`, `git`, `python3` without running upstream code or network calls; add `--repo /abs/path/to/ontology-anything` to check pinned SHA-256 digests).
2. **Choose the safest execution mode**: start with `--offline` on tables, code, chats, and records (zero LLM calls). For prose, images, audio, or video on sensitive data, prefer a local `ollama` or `openai_compatible` endpoint (`--base-url http://localhost:11434/v1`) instead of OpenRouter (`OPENROUTER_API_KEY`).
3. **Lock down service bindings and limits**: before running `ontology-anything serve` or Docker, override `http_addr` and `grpc_addr` in `ONTOLOGY_CONFIG` to `127.0.0.1` (or place behind an authenticated reverse proxy/network boundary) rather than exposing default `0.0.0.0:8080` and `0.0.0.0:50051`. Keep payload limits (`sync_max_bytes`, `async_max_bytes`, `max_concurrent_requests`) bounded.
4. **Validate schemas and inspect `held` outputs**: pass `--schema <file>` (YAML, JSON, LinkML, OWL, SHACL, SQL DDL, JSON Schema, GraphQL SDL, Neo4j OGS, or plain English) and verify with `ontology-anything schema <file>`. Use `--loss-report` when converting to lossier formats such as `mermaid`.
5. **Gate side-effecting and untrusted operations**: obtain explicit user approval before running `cargo install`, downloading release binaries, running Docker builds, fetching remote URLs as inputs, executing custom Python/JS `--strategy` or `--verifier` plugin scripts, exporting sensitive documents to cloud LLMs, or invoking `ontology-anything skill install` (which writes to live `~/.agents/skills/`).

## Examples

- Offline extraction with schema validation and Mermaid graph export:
  ```sh
  ontology-anything extract examples/team.csv --schema examples/team.schema.yaml --offline
  ontology-anything extract examples/mixed/ --offline --merge -f mermaid --loss-report
  ```
- Local Ollama extraction without sending documents to a cloud API:
  ```sh
  ontology-anything extract notes.md --base-url http://localhost:11434/v1 --model llama3.1
  ```
- Verify a local upstream checkout against the pinned manifest:
  ```sh
  python3 scripts/preflight.py --repo /abs/path/to/ontology-anything --json
  ```

## Best practices

- Treat extracted facts as grounded only when verified in the source; review the `held` array instead of disabling `--verifier` (`off`).
- Never commit `OPENROUTER_API_KEY` or raw sensitive source files into config repos or logs; pass keys via environment variables when cloud extraction is approved.
- Keep `ontology-anything` pinned to `70ed464b4562df8495e65836a2cafdcfa81c1747` during evaluation and re-audit `SECURITY.md`, Cargo dependencies, and parser bounds before upgrading.
- Pair `ontology-anything` outputs cleanly with downstream stages: `property_graph` for graph integration/verification, or `auto_ontology_mcp` JSON for `auto-ontology` stores.

## References

- [references/upstream.md](references/upstream.md) — pinned commit details, input/schema/output matrix, install flows, and security caveats.
- [references/source.json](references/source.json) — SHA-256 digests and GitHub blob URLs for audited upstream files.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file pin checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — authored routing, security, and boundary eval scenarios.
