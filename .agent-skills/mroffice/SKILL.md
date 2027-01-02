---
name: mroffice
description: "Deploy, build, and orchestrate open-source AI office suite editors for documents, spreadsheets, and presentations using XinaTian/MROffice."
license: "AGPL-3.0"
metadata:
  source: "https://github.com/XinaTian/MROffice"
  vendored: "false"
---

# MROffice

Clean-room operator guide for [XinaTian/MROffice](https://github.com/XinaTian/MROffice).

> **License & vendoring boundary:** Upstream MROffice is licensed under **AGPL-3.0** (with additional GPL/LGPL proofing dictionaries and font notices). This catalog entry vendors **zero** upstream source code, fonts, or WebAssembly (`.wasm`) binaries; clone or install upstream separately only when you accept its license terms.

## When to use

- Deploying, configuring, or orchestrating MROffice document, spreadsheet, and presentation editors from an external checkout or package.
- Checking local prerequisites before running upstream MROffice or its MCP server.

## Workflow

1. Run `python3 -B scripts/preflight.py --json` to confirm offline prerequisites without executing upstream code.
2. Obtain MROffice directly from `https://github.com/XinaTian/MROffice` (pinned commit/release) into a separate workspace directory outside this catalog.
3. Review AGPL-3.0 obligations, network exposure (`localhost` binding), and MCP configuration before starting any server.
4. Keep credentials and documents out of version control.

## Guardrails

- Do not vendor upstream AGPL-3.0 code or compiled `.wasm` runtimes into MIT-licensed repositories.
- Require explicit user approval before running remote installers, package downloads, or local HTTP servers.
- Do not bind editor or MCP endpoints to `0.0.0.0` without authentication and explicit opt-in.
