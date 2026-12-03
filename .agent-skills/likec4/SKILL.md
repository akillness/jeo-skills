---
name: likec4
description: >
  Operate likec4/likec4, an architecture-as-code modeling language and live diagram generator inspired by the C4 model and Structurizr DSL. Use when modeling complex software architecture, creating declarative system diagrams (.c4/.likec4), exporting to interactive web views, PNG, D2, or Mermaid, generating React/Webcomponent visual artifacts, or querying architecture models via MCP (@likec4/mcp). Do not use for raw UML sequence diagram tracing (route to plantuml or mermaid). Triggers on: likec4, architecture as code, c4 model, software architecture diagram, likec4 export, live architecture diagrams, likec4 dsl.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Operates alongside Node.js 18+ and modern AI coding agent harnesses.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/likec4/likec4
  upstream_commit: 9c5d75f87bec9df87dd0ebb6001c3e8caae9c5a4
  pinned_at: "2026-11-29"
---
# LikeC4 (`likec4/likec4`)

Source-pinned operator guide for `likec4/likec4` (MIT), providing verified instructions and offline preflight validation for software architecture-as-code and live diagramming.

## When to use this skill

- Operate likec4/likec4, an architecture-as-code modeling language and live diagram generator inspired by the C4 model and Structurizr DSL. Use when modeling complex software architecture, creating declarative system diagrams (.c4/.likec4), exporting to interactive web views, PNG, D2, or Mermaid, generating React/Webcomponent visual artifacts, or querying architecture models via MCP (@likec4/mcp). Do not use for raw UML sequence diagram tracing (route to plantuml or mermaid). Triggers on: likec4, architecture as code, c4 model, software architecture diagram, likec4 export, live architecture diagrams, likec4 dsl.
- Triggers on: likec4, architecture-as-code, c4-model, software-architecture, diagram-generation, c4-dsl, interactive-diagrams.
- Boundary: Gate all long-running server daemons (`likec4 start`), mass file exports, or package installations with user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Verify Node.js/npm environment and initialize LikeC4 project: `npx likec4@latest init` or `npm install -D likec4`**
3. **Author architecture specifications in `.c4` / `.likec4` source files defining model elements, relationships, and custom views**
4. **Validate and preview architecture interactively: `npx likec4 start` for live preview or `npx likec4 build` for static export**
5. **Export diagrams to static targets on demand: `npx likec4 export png` / `npx likec4 export mermaid` / `npx likec4 export d2`**
6. **Generate typed React or webcomponent bindings using `npx likec4 codegen react`**
7. **Gate continuous background daemon processes (`start`) and bulk export overwrites with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
