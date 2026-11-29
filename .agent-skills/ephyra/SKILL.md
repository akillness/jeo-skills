---
name: ephyra
description: >
  Operate datadog-labs/ephyra, an agentic property-based testing and inductive generator synthesis framework by Datadog Systems Research. Use when specifying mathematical invariants, coverage-guided hill-climbing generator optimization, differential fuzzing, or triage of deep state edge cases across Rust, SQLite, PostgreSQL, and distributed database systems. Do not use for basic unit test scaffolding (route to testing) or pure browser UI interactions. Triggers on: ephyra, property-based testing, agentic testing, datadog ephyra, inductive test generator, coverage guided property test, datadog-labs/ephyra.
allowed-tools: Read Glob Grep Bash
compatibility: Rust / Cargo, LLVM coverage instrumentation, LLM coding agents. Preflight runs offline in Python 3.10+.
license: MIT
metadata:
  version: "1.0.0"
  source: https://github.com/datadog-labs/ephyra
  upstream_commit: e80b0cafb23432b3f4952424c3627fe2b4538436
  pinned_at: "2026-11-27"
---
# Ephyra (`datadog-labs/ephyra`)

Source-pinned operator guide for `datadog-labs/ephyra` (MIT), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate datadog-labs/ephyra for property-based testing and inductive test generator synthesis with LLM agents.
- Formulate properties and oracles: Crash (panic/assert/hang), Round trip (`decode(encode(x)) == x`), Reference model, and Invariants.
- Triggers on: ephyra, property-based testing, agentic testing, datadog ephyra, inductive test generator, coverage guided property test.
- Cross-routing boundaries: route out to `testing` for standard unit mocks or `code-quality` for linters.

## Instructions

1. **Run offline preflight first** to confirm tool availability and pinned file integrity:
   ```bash
   python3 scripts/preflight.py --json
   ```

2. **Verify installation channels & environment prerequisites**:
   - Official repository: `git clone https://github.com/datadog-labs/ephyra`
   - Rust crate dependency: `ephyra = "0.0.1"` in `[dev-dependencies]`
   - CLI companion: `cargo install ephyra-cli` (provides `ephyra guide`, runner, and coverage loop)
   - Enable debug assertions: build with `debug-assertions = true` and `overflow-checks = true` in release/test profiles.

3. **Execute verified agent workflows**:
   - **Decide Oracles**: Define expected behavior before generating inputs (crash, round-trip, reference model, invariant).
   - **Inductive Generator Synthesis**: Start from minimal valid generators; Ephyra measures LLVM code coverage and rewrites generators to reach uncovered branches.
   - **Case Minimization & Triage**: When a property fails, isolate the minimal input reproducing the failure and save a regression test fixture.
   - **Non-Rust Systems**: Drive external databases, compilers, or CLIs via small Rust harness crates communicating over FFI, stdio, or socket connections.

4. **Gate sensitive mutating operations & respect boundaries**:
   - Do not mutate host workspace `Cargo.toml` or lockfiles without explicit user approval; prefer separate test crates where appropriate.
   - Restrict generator loops from invoking destructive system calls (`rm -rf`, raw network sockets) during unconstrained input fuzzing.

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
