---
name: stack
description: Technology stack, library choices, and the reasoning behind them. Load when working with specific technologies or making decisions about libraries and tools.
triggers:
  - "library"
  - "package"
  - "dependency"
  - "which tool"
  - "technology"
edges:
  - target: context/decisions.md
    condition: when the reasoning behind a tech choice is needed
  - target: context/conventions.md
    condition: when understanding how to use a technology in this codebase
# Broad inventory: ground only claims embodied by a small number of symbols.
# Entry shape: { node: "function:<tier-1-id>", fingerprint: "mh2:64:<base64url>" }
grounds_to: []
last_updated: 2026-12-09
mex:
  id: mx_01M9DPYH3KVWHMHDBKXD60YZ82
  type: architecture
  status: promoted
  revision: 3
  title: stack
  relations:
    - type: related_to
      target: mx_01M9DPYGNXQNYNZ6ZYWQ8ZE40W
      note: when the reasoning behind a tech choice is needed
    - type: related_to
      target: mx_01M9DPYGG9K4JSZ0SSC285F7V7
      note: when understanding how to use a technology in this codebase
---

# Stack

## Core Technologies
- Python 3.11+ drives catalog validators, the router CLI, workspace setup automation, the `ctx` lifecycle package, and unittest harnesses.
- Node.js 22.13+ runs Jev prompt-time skill routing modules, routing-index generation, and `node --test` suites.
- POSIX shell scripts and macOS launchd agents manage incremental host synchronization and local inference daemon supervision.

## Key Libraries & Tools
No external package manifest is required at the repo root; runtime dependencies come from the Python standard library, Node built-ins, and globally provisioned user tools:
- Deterministic code graph and living Markdown wiki managed locally under `.mex/` via the installed mex CLI (`0.8.5+`).
- Workspace vector/lexical code search managed under `.zvec-grep/` with the local potion-code embedding model.
- Global wiki vault community graph maintained under the user's shared wiki vault via Graphify.
- Local loopback inference servers (`:18017`, `:8017`, `:18018`, `:18019`) backing Jev classification, BGE-M3 embeddings, and cross-encoder reranking.
- Shared symbol index (`.jeo/db/jeo.db`) delegated by `scripts/jeox.py` to the sibling `jeo-code` toolchain.

## What We Deliberately Do NOT Use
- Hardcoded per-skill routing branches or manual domain glossaries: Jev routing uses corpus-IDF BM25, CSLS embeddings, reranker logits, OpenSpace priors, and 5-turn anti-repetition penalties.
- Per-host copied skill trees once symlinked: host directories symlink individual skill folders into `~/.agents/skills` cleanly without duplicating packages.
- Unbounded global vault rebuilds on repo pushes: git pre-push checkpoints scope to `mex`, while global vault/graphify refreshes honor a 600s cooldown.

## Version Constraints
- Python >= 3.11 (`tomllib` stdlib required by host MCP setup and regression suites).
- Node.js >= 22.5 (required by ESM `jev/*.mjs` and mex graph tooling).
- Local `zvec-grep` (`0.2.2`) pinned to the `local/potion-code-16m-v2` embedding model.
