# Upstream Provenance: `NVIDIA/auto-ontology`

- **Repository**: <https://github.com/NVIDIA/auto-ontology>
- **Pinned Commit**: `48dd4938aacaa8d8a80b87399cb5247abed94058` (`2026-12-17`)
- **License**: `Apache-2.0`
- **Primary Interface**: `hybrid`

## Installation & Setup Channels

- Repository: `git clone https://github.com/NVIDIA/auto-ontology.git`
- Local stack & deployment: `uv` (`pyproject.toml`, `uv.lock`), `docker-compose.yml`, `helm/`, `DEPLOYMENT.md`
- Agent interfaces: `mcp/`, CLI, REST API, and upstream `skills/` directory

## Key Architecture & Concepts

- **Governed Semantic Layer**: Drafts and reconciles business concepts, joins, provenance, and calculation formulas from schemas, metadata, and query history (`#1` BEAVER & BIRD-Interact leaderboards).
- **Apache Ossie Portability**: Keeps ontologies portable across agent harnesses and complements existing semantic models.
- **Human Certification Loop**: Auto-drafting accelerates initial modeling, while expert edits/certification remain mandatory for critical business logic.
- **Boundaries**: Route RDF/OWL/SHACL ontology engineering to `open-ontologies` and single-file RDF archive queries to `rete`.
