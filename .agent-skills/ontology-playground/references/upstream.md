# Upstream Reference: `microsoft/Ontology-Playground`

- **Repository**: <https://github.com/microsoft/Ontology-Playground>
- **Branch / Pinned Commit**: `main` @ `7bf7acb427424ce68f917fa26f484fb06ca42051` (`2026-10-22T09:29:06Z`)
- **Status / Version**: Preview (`0.0.0`, README notes AI-assisted development)
- **License**: `MIT` (verified in `LICENSE`, Copyright Microsoft Corporation; trademark notice applies)

## Core Architecture & Capabilities

- **Stage 3 Role (Visual Ontology Design & RDF/XML Export)**: Static React 19 + TypeScript 5 + Vite + Cytoscape.js (`fcose`) web app for learning ontologies and Microsoft Fabric IQ without a mandatory backend.
- **Visual Designer**: Split-pane entity/property/relationship editor with cardinality, live graph preview, 50-level undo/redo, 5 domain starter templates, and real-time validation. Ontologies with `>=1,000` projected elements remain viewer-only.
- **Ontology Catalogue**: Official (6 domains: Retail, E-Commerce, Healthcare, Finance, Manufacturing, Education), community, and external entries published as lightweight `catalogue.json` plus content-addressed `catalogue-payloads/` and byte-preserving `catalogue-sources/`.
- **RDF/XML Import & Export**: Preserves original bytes, blank nodes, OWL restrictions, RDF lists, SHACL triples, and RDF 1.2 directional language literals. Source-backed edits stay bounded to unambiguous labels, comments, and direct named-class `rdfs:subClassOf` edges. Playground-authored models can export round-trip or standards OWL + SHACL RDF/XML. **Turtle input is not supported.**
- **Parser Safety Bounds**: Rejects `DOCTYPE` declarations and named-graph output; caps inputs at 8 MiB, 250,000 unique statements, and 16,384 chars per expanded IRI-like term; never fetches `owl:imports` or executes SHACL rules.
- **Learning & Embeds**: Ontology School (9 courses, presentation mode, interactive quizzes), 5 quests, NL query preview, command palette (`Ctrl+K` / `Cmd+K`), and self-contained `ontology-embed.js` widget (with bundled RDF worker).

## Local Install, Validation & Hosting

- Prerequisites: Node.js 18+ and npm 9+ (static app); Node.js 20+ for optional `api/` Azure Functions v4.
- Commands: `npm install`, `npm run dev` (`http://localhost:5173`), `npm run build`, `npm test`, `npm run test:performance` (Chromium budget checks), `npm run validate` (`-- --profile external <file.rdf>`).
- Official deployment: GitHub Pages (`.github/workflows/deploy-ghpages.yml`) publishes only static `build/`; Azure Static Web Apps is optional. Preserve prior `catalogue-payloads/` and `catalogue-sources/` files when replacing `catalogue.json`.

## Optional Backend (`api/`) & Security Caveats

- **Disabled by default**: `VITE_ENABLE_AI_BUILDER=false` and `AI_CONNECTORS_ENABLED=false`. Both AI Functions (`/api/generation-connector`, `/api/generate-ontology`) require function keys.
- **Gateway requirement**: A function key is not end-user auth. Before enabling AI generation, deploy an authenticated, CSRF/quota/spend-enforcing gateway in front of `api/` with server-side key injection, set `AI_ALLOWED_ORIGIN` to one exact origin, and block direct backend bypass.
- **Secret hygiene**: Never put Azure OpenAI keys or function keys in `VITE_*` variables, URLs, or browser storage; never commit `api/local.settings.json`.
- **External PR & Fabric boundaries**: One-click GitHub Catalogue PR (device flow) applies only to Playground-authored models, not raw source-backed RDF; direct Fabric push is disabled for source-backed documents to avoid dropping preserved statements.
- **Security audit**: Perform a security review of the Preview/AI-assisted codebase and optional Functions/OAuth proxy before enterprise hosting.

## 6-Stage Ontology Lifecycle Boundaries

| Stage | Skill | Primary Responsibility |
| --- | --- | --- |
| 1. Structured extraction | `auto-ontology` | DB schemas, metadata & SQL history → Apache Ossie semantic layer |
| 2. Unstructured extraction | `ontology-anything` | Docs, Korean HWP, PDF, images, audio/video → grounded ontology + provenance |
| 3. Visual design | `ontology-playground` | Browser visual ontology designer, Fabric IQ catalogue & RDF/XML export |
| 4. KG integration | `helix-foundry` | Multi-source DB/doc workspace loaded into HelixDB + DuckDB |
| 5. Catalog governance | `unity-ontology` | Unity Catalog `ontology` branch Pages, Snippets, Domains, permissions & MCP |
| 6. Logic validation | `open-ontologies` | OWL/SHACL reasoning, blast-radius diffing, rollback & formal certificates |
