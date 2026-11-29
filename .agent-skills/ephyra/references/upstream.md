# Upstream Provenance: `datadog-labs/ephyra`

- **Repository**: <https://github.com/datadog-labs/ephyra>
- **Pinned Commit**: `e80b0cafb23432b3f4952424c3627fe2b4538436` (`2026-11-27`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/datadog-labs/ephyra`
- Library dependency: `ephyra = "0.0.1"` in `[dev-dependencies]`
- CLI utility: `cargo install ephyra-cli`
- Required build tools: `cargo`, `rustc`, LLVM coverage tools

## Key Architecture & Concepts

- **Inductive Property-Based Testing**: Unlike deductive coverage-guided fuzzing (CGF) that mutates inputs, Ephyra inductively synthesizes and rewrites generative programs to explore unreached code regions.
- **Agent-First Workflow**: Designed specifically for LLM coding agents autonomously researching and discovering deep invariant bugs.
- **Track Record**: Uncovered 70+ bugs in SQLite, 20 bugs in PostgreSQL, 25 bugs in Lean, as well as TigerBeetle and FoundationDB issues.

## Boundaries & Cross-Routing

- Gate modifying target application lockfiles or production code; place tests in dedicated test modules or separate test crates.
- Restrict fuzzing execution from executing arbitrary shell commands or writing outside assigned scratch test directories.
