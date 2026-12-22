---
name: ontology-playground
description: >
  Operate microsoft/Ontology-Playground (Preview, MIT), the static browser-based visual ontology
  designer, Cytoscape.js graph explorer, and Microsoft Fabric IQ learning hub with Ontology
  School, embeddable widgets, and lossless or OWL/SHACL RDF/XML export. Use when visually
  authoring or exploring ontologies in the browser, browsing the official/community RDF catalogue,
  validating catalogue entries, embedding ontology-embed.js, or running Ontology Playground
  locally with Vite. Note Preview/AI-assisted status, no Turtle input (RDF/XML and JSON only),
  viewer-only mode at 1000+ elements, and disabled-by-default Azure Functions api/. Differentiate
  from ontology-anything (extraction), auto-ontology (structured DB schemas), helix-foundry
  (multi-source KG), unity-ontology (catalog governance), open-ontologies (formal reasoning), and
  orionbelt-ontology-builder (Streamlit workbench). Triggers on: ontology-playground, Ontology
  Playground, Fabric IQ ontology designer, microsoft/Ontology-Playground.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Static frontend uses Node.js 18+ and npm 9+ (Vite, React 19, TypeScript 5, Cytoscape.js). Optional Azure Functions v4 api/ uses Node.js 20+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/microsoft/Ontology-Playground
  upstream_commit: 7bf7acb427424ce68f917fa26f484fb06ca42051
  pinned_at: "2026-12-22"
---

# Ontology Playground (`microsoft/Ontology-Playground`)

Source-pinned operator guide for `microsoft/Ontology-Playground` (**Preview**, `MIT`, commit `7bf7acb427424ce68f917fa26f484fb06ca42051`). Stage 3 of the 6-stage ontology lifecycle: browser-based visual ontology authoring, exploration, and RDF/XML export. Zero upstream source code is vendored in `jeo-skills`.

## When to use this skill

- Explore pre-built official/community/external RDF ontologies, design or edit visual entity-relationship graphs in the browser, teach Microsoft Fabric IQ concepts via Ontology School (9 courses, quests, presentation mode), or embed `ontology-embed.js`.
- Run local static dev/build/validation workflows (`npm run dev`, `npm run build`, `npm run validate`, `npm test`) or plan a static GitHub Pages / Azure Static Web Apps deployment.
- **6-Stage Ontology Routing**:
  - Stage 1 (structured DB schemas / SQL history): `auto-ontology`
  - Stage 2 (unstructured / Korean HWP / multimodal docs with provenance): `ontology-anything`
  - Stage 3 (browser visual design & RDF/XML export): **`ontology-playground`** (this skill; route Python/Streamlit OWL+SKOS workbenches to `orionbelt-ontology-builder`)
  - Stage 4 (multi-source DB/doc KG integration): `helix-foundry` (or Python pipeline `semantica`)
  - Stage 5 (catalog governance, permissions & definitions): `unity-ontology`
  - Stage 6 (OWL/SHACL logic validation, diffs & proofs): `open-ontologies` (or immutable `.rete` archives via `rete`)
- **License & Security Caveats**: `MIT` (verified in `LICENSE`, Copyright Microsoft Corporation; Microsoft trademark guidelines apply). Explicitly marked **(Preview)** and **developed with AI-assisted coding** (`0.0.0`). Optional `api/` Azure Functions v4 AI builder and GitHub OAuth PR proxy are **disabled by default** (`AI_CONNECTORS_ENABLED=false`) and require a security audit plus an authenticated, quota/CSRF-enforcing gateway before enabling.

## Instructions

1. **Run offline preflight first**: `python3 scripts/preflight.py --json` (checks `node`, `npm`, `npx`, `git`, `python3` without running upstream code or network calls; add `--repo /abs/path/to/Ontology-Playground` to verify pinned SHA-256 digests).
2. **Default to the static zero-backend frontend**: run `npm install`, `npm run dev` (`http://localhost:5173`), `npm run build` (emits `build/` with `catalogue.json`, content-addressed `catalogue-payloads/`, `catalogue-sources/`, and `ontology-embed.js`), `npm test`, and `npm run validate` against RDF catalogue entries.
3. **Respect import/export format and size boundaries**:
   - **Turtle input is not supported** — import RDF/XML (or legacy JSON/YAML/CSV when `VITE_ENABLE_LEGACY_FORMATS=true`).
   - Source-backed RDF uses bounded editing (unambiguous labels, comments, and direct named-class `rdfs:subClassOf` edges) to preserve original bytes and unsupported triples; Playground-authored ontologies export in either the round-trip profile or standards OWL + SHACL profile.
   - Graphs with `>=1,000` projected elements open in the viewer only (not the full Designer). Hard parser bounds reject `DOCTYPE`, named graphs, files `>8 MiB`, or `>250,000` unique statements; SHACL rules and `owl:imports` stay inert.
4. **Keep optional `api/` and OAuth strictly gated**: never commit `api/local.settings.json`, never place Azure OpenAI keys or Azure Functions keys in `VITE_*` variables or browser storage, and require explicit owner approval plus an authenticated, CSRF/quota/spend-enforcing gateway before setting `AI_CONNECTORS_ENABLED=true` or `VITE_ENABLE_AI_BUILDER=true`.
5. **Gate external submissions and deploys**: require explicit user approval before running `git clone`, `npm install`, GitHub device-flow one-click catalogue PR submissions (only for Playground-authored models, not raw source-backed RDF), Fabric pushes, or GitHub Pages / Azure SWA deployments.

## Examples

- Verify local checkout pin and Node tooling offline:
  ```sh
  python3 scripts/preflight.py --repo /abs/path/to/Ontology-Playground --json
  ```
- Build static app, embeddable widget, and validate catalogue RDF locally:
  ```sh
  npm install && npm run validate && npm test && npm run build
  ```
- Check a standalone external RDF/XML file (requires companion `metadata.json`; never dereferences external URLs):
  ```sh
  npm run validate -- --profile external path/to/standalone.rdf
  ```

## Best practices

- Retain previous content-addressed `catalogue-payloads/` and `catalogue-sources/` artifacts when deploying an updated static index so already-open pages stay consistent.
- When moving from visual design to automated reasoning, export standards OWL + SHACL RDF/XML and validate logic/conflicts in `open-ontologies` before production rollout.
- Treat `VITE_ENABLE_AI_BUILDER=true` outputs as untrusted drafts requiring human review and Fabric-valid property validation.
- Keep `microsoft/Ontology-Playground` pinned to `7bf7acb427424ce68f917fa26f484fb06ca42051` and review `SECURITY.md`, `api/`, and `docs/embed-security.md` before enterprise hosting.

## References

- [references/upstream.md](references/upstream.md) — pinned commit details, static vs optional `api/` architecture, RDF parser limits, and security caveats.
- [references/source.json](references/source.json) — SHA-256 digests and GitHub blob URLs for audited upstream files.
- [scripts/preflight.py](scripts/preflight.py) — offline tool discovery and selected-file pin checker (`runtime_verified=false`).
- [evals/evals.json](evals/evals.json) — authored routing, security, and boundary eval scenarios.
