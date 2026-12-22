---
name: unity-ontology
description: >
  Operate the experimental unitycatalog/unitycatalog ontology branch (0.9.0-SNAPSHOT, Apache-2.0,
  targeting Unity Catalog 1.0), which adds a governed context layer over catalogs, tables, and
  wikis via curated Pages/Typed Pages (gold), synced Snippets (bronze), tag-backed Domains,
  RDF/OWL import/export, and a Streamable HTTP MCP endpoint (/api/2.1/unity-catalog/mcp/ontology).
  Use when evaluating Unity Ontology prototype demos, syncing Markdown/CSV knowledge connectors,
  configuring bearer-token access filtering, or wiring the 5 ontology MCP tools. Auth is OFF by
  default in local/demo starts; Ossie/OKF and auto-promotion remain planned. Differentiate from
  auto-ontology (SQL schema drafting), ontology-anything (unstructured extraction),
  ontology-playground (visual designer), helix-foundry (KG workspace), and open-ontologies
  (formal validation). Triggers on: unity-ontology, Unity Ontology, unitycatalog ontology branch,
  uc-knowledge.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Upstream ontology branch server needs JDK 17+ (17/21/25 tested), Python 3.11+ with uv (ai/knowledge), and Docker/Rust/cargo/Bun/buf for the full interactive UI demo.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/unitycatalog/unitycatalog
  upstream_branch: ontology
  upstream_commit: b71d00c6a4ce56a24d05c8c3d056de25d1f749cf
  pinned_at: "2026-12-22"
---

# Unity Ontology (`unitycatalog/unitycatalog` `ontology` branch)

Source-pinned operator guide for the experimental **`ontology` branch** of `unitycatalog/unitycatalog` (`0.9.0-SNAPSHOT` / `unitycatalog-knowledge 0.1.0.dev0`, `Apache-2.0`, commit `b71d00c6a4ce56a24d05c8c3d056de25d1f749cf`, **not** `main`). Stage 5 of the 6-stage ontology lifecycle: catalog governance combining definitions, data asset links, and access permissions. Zero upstream source code is vendored in `jeo-skills`.

## When to use this skill

- Evaluate or run the Unity Ontology prototype on the `ontology` branch (coming in Unity Catalog 1.0), combining curated modeled **Pages / Typed Pages** (gold: Class, Property, Relationship) and synced learned **Snippets** (bronze: Markdown folders, CSV glossaries) inside tag-backed **Domains**.
- Sync wiki/glossary sources with `uc-knowledge sync`, import RDF/OWL via `uc-knowledge-import-rdf`, export Turtle/OWL via `GET /knowledge/export?format=TURTLE`, or connect agents over Streamable HTTP MCP (`/api/2.1/unity-catalog/mcp/ontology`).
- **6-Stage Ontology Routing**:
  - Stage 1 (structured DB schemas / SQL history): `auto-ontology`
  - Stage 2 (unstructured / Korean HWP / multimodal docs with provenance): `ontology-anything`
  - Stage 3 (browser visual design & RDF/XML export): `ontology-playground` (or Streamlit OWL/SKOS `orionbelt-ontology-builder`)
  - Stage 4 (multi-source DB/doc KG integration): `helix-foundry` (or Python pipeline `semantica`)
  - Stage 5 (catalog governance, permissions & definitions): **`unity-ontology`** (this skill)
  - Stage 6 (OWL/SHACL logic validation, diffs & proofs): `open-ontologies` (or immutable `.rete` archives via `rete`)
- **Experimental, License & Security Caveats**: `Apache-2.0` (`LICENSE` + `NOTICE`, Databricks / LF AI & Data Foundation sandbox project). Prototype APIs are evolving/unstable; Apache Ossie/OKF interchange and automatic snippet-to-page promotion are **planned, not shipped**. **Authorization is OFF by default** in local/demo starts (every request is allowed unless `--auth` is enabled). Complete a security audit before connecting enterprise catalogs or exposing `:8080`/MCP.

## Instructions

1. **Run offline preflight first**: `python3 scripts/preflight.py --json` (discovers `java`, `python3`, `uv`, `bun`, `cargo`, `buf`, `docker`, `git` without running upstream code or network calls; add `--repo /abs/path/to/unitycatalog` to check pinned SHA-256 digests against the `ontology` branch checkout).
2. **Checkout the exact `ontology` branch pin**: do not use `main`. Verify the branch (`b71d00c6a4ce56a24d05c8c3d056de25d1f749cf`, 12 ahead / 128 behind `main` at pin time) before inspecting or running `examples/knowledge-demo`.
3. **Understand access-control semantics honestly**:
   - Start demos with `./run_demo.sh up --auth` whenever testing permissions; keep `:8080`/`:8081`/`:5173` loopback-only.
   - Table permissions hide restricted *links* on Pages and hide Snippets linking to unreadable tables in MCP search — **Page bodies themselves are NOT filtered by table permissions** (they depend only on domain visibility and `DRAFT`/`PUBLISHED` state).
   - Sources, syncs, direct snippet reads, and ontology exports require metastore admin; `ontology_create_page` creates `DRAFT` pages only (agents never publish).
4. **Guard sync replacements and RDF imports**: `uc-knowledge sync` replaces all snippets for a source; the server fail-safe refuses syncs removing `>10` snippets AND `>75%` of a source's snippets unless `--force` is explicitly approved. Pass `--dry-run` first with `uc-knowledge-import-rdf` before publishing Pages.
5. **Gate mutations and installs**: require explicit user confirmation before cloning/building with `build/sbt`, `uv sync --all-extras`, `bun install`, starting `run_demo.sh`, storing or passing bearer tokens (`UC_TOKEN`, `.data/analyst.token`), running `--force` syncs, publishing Pages, or editing MCP client configs.

## Examples

- Run the interactive demo with authorization enabled (after explicit approval):
  ```sh
  cd examples/knowledge-demo
  ./run_demo.sh up --auth
  ./run_demo.sh sync && ./run_demo.sh showcase && ./run_demo.sh ontology
  ```
- Sync a Markdown wiki folder as bronze Snippets and dry-run an RDF import:
  ```sh
  uc-knowledge sync markdown_folder --create-source "Team wiki" \
    --option root=./team-wiki --option base_url=https://wiki.example.com \
    --uri http://localhost:8080
  uc-knowledge-import-rdf --file ontology.ttl --domain customers --dry-run
  ```
- Verify a local `ontology` branch checkout offline:
  ```sh
  python3 scripts/preflight.py --repo /abs/path/to/unitycatalog --json
  ```

## Best practices

- Never assume `main` contains Unity Ontology prototype code; keep references explicitly pinned to branch `ontology` @ `b71d00c6a4ce56a24d05c8c3d056de25d1f749cf`.
- Keep bearer tokens (`UC_TOKEN`, admin/analyst tokens) in ephemeral shell env or ignored local files, never in committed MCP configs or prose.
- Route formal OWL/SHACL contradiction checking and rollback proofs to `open-ontologies` before curators publish breaking Typed Page changes.
- Treat snippet-to-page promotion as a human curator gate and instruct agents to prefer `PUBLISHED` Pages over `snippet` results when definitions conflict.

## References

- [references/upstream.md](references/upstream.md) — `ontology` branch status, Pages/Snippets/Domains model, 5 MCP tools, permissions matrix, and security caveats.
- [references/source.json](references/source.json) — SHA-256 digests and GitHub blob URLs pinned to commit `b71d00c6a4ce56a24d05c8c3d056de25d1f749cf` on branch `ontology`.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file pin checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — authored routing, security, branch-pin, and permission eval scenarios.
