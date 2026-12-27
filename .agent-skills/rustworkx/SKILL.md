---
name: rustworkx
description: >
  Build and migrate high-performance graph and DAG workloads with Qiskit/rustworkx (0.18.1, Apache-2.0)
  for Python (PyGraph, PyDiGraph, PyDAG, integer-indexed petgraph backend, NumPy interop) and the Rust
  rustworkx-core crate (petgraph 0.8 algorithms, MSRV 1.85, edition 2024). Use when choosing PyGraph vs
  PyDiGraph/PyDAG, handling multigraph=True defaults and deletion index holes, migrating NetworkX code,
  tuning Rayon parallelism, serializing safely, or calling rustworkx-core from Rust. Do not use for
  codebase knowledge graphs (route to graphify or spannercg), RDF/OWL ontologies or GraphRAG (route to
  open-ontologies, semantica, or agentic-graphrag-blueprint), LLM state graphs (route to
  langgraph-fundamentals), or static diagramming (route to diagram-design or drawio). Triggers on:
  rustworkx, PyGraph, PyDiGraph, PyDAG, rustworkx-core, petgraph algorithms, networkx_converter,
  NetworkX to rustworkx, rustworkx DAG, rustworkx shortest path.
allowed-tools: Read Glob Grep Bash
compatibility: Offline preflight runs in Python 3.10+. Upstream rustworkx 0.18.1 requires Python >=3.10 and numpy>=1.16.0,<3 (optional rustworkx[mpl], rustworkx[graphviz] + Graphviz); rustworkx-core 0.18.1 requires Rust edition 2024 and MSRV 1.85 (re-exports petgraph 0.8).
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/Qiskit/rustworkx
  upstream_commit: 736a1bc382ef15a4c864b068d433436fb6dfaf5d
  release_tag: "0.18.1"
  pinned_at: "2026-12-28"
---
# Rustworkx (`Qiskit/rustworkx`)

Clean-room operator and API guide for [`Qiskit/rustworkx`](https://github.com/Qiskit/rustworkx) release `0.18.1` (pinned commit `736a1bc382ef15a4c864b068d433436fb6dfaf5d`, `Apache-2.0`, docs at [rustworkx.org](https://www.rustworkx.org/)). Zero upstream source code, documentation, or binaries are vendored in this skill.

## When to use this skill

- Build or optimize Python graph and DAG analytics using `PyGraph`, `PyDiGraph`, or `PyDAG` backed by Rust and `petgraph` `0.8`.
- Migrate NetworkX pipelines (`networkx_converter`, integer index mapping, `multigraph=True` defaults, payload vs index methods, cycle-checking trade-offs).
- Call `rustworkx-core` (`0.18.1`, no optional Cargo features in this release) directly from Rust alongside its re-exported `petgraph` types.
- Select verified shortest-path, DAG, connectivity, centrality, matching, coloring, isomorphism, planarity, layout, generator, or safe serialization APIs.
- Tune performance (`node_count_hint`/`edge_count_hint`, bulk inserts, callback minimization, `parallel_threshold` / `RAYON_NUM_THREADS`).
- **Boundaries & route-outs**: do not use for codebase knowledge graphs, RDF/OWL ontologies, GraphRAG pipelines, LLM state graphs, or static architecture diagrams — see [references/route-outs.md](references/route-outs.md) for catalog slugs.

## Quickstart install

```bash
# Python (prebuilt wheels for Python >=3.10; requires numpy>=1.16.0,<3)
pip install rustworkx
uv add rustworkx

# Optional Python visualization extras
pip install 'rustworkx[mpl]'       # matplotlib>=3.0 for mpl_draw
pip install 'rustworkx[graphviz]'  # pillow>=5.4 (+ system Graphviz) for graphviz_draw
pip install 'rustworkx[all]'       # both matplotlib and pillow

# Rust crate (edition 2024, MSRV 1.85, re-exports petgraph 0.8)
cargo add rustworkx-core@0.18.1
```

> Source builds require Rust `>=1.85`, Cargo, and `maturin>=1.9,<2.0`. Editable installs (`pip install -e .`) do **not** compile the Rust extension module; rebuild wheels with `maturin build` or `pip install .` and run Python outside the repository root shim.

## Core index-based semantics

- **Graph types**: `PyGraph` (undirected), `PyDiGraph` (directed), and `PyDAG` (backwards-compatibility subclass/alias of `PyDiGraph` defined in `rustworkx/__init__.py`).
- **Integer indices & capacity**: nodes and edges are identified by integer indices up to `2^32 - 1` (4,294,967,294 each), storing arbitrary Python objects as payloads.
- **`multigraph=True` by default**: both `PyGraph` and `PyDiGraph` allow parallel edges unless `multigraph=False` is passed at construction time (immutable after creation; when `False`, adding a parallel edge updates the existing edge payload).
- **`check_cycle=False` by default**: on `PyDiGraph`/`PyDAG`, real-time cycle enforcement is off for speed. Enable `check_cycle=True` (at init or via attribute) only when strict DAG invariants are needed, and prefer `add_child`/`add_parent` to avoid repeated cycle scans.
- **Stable indices with holes on deletion**: removing a node or edge leaves holes in `node_indices()` / `edge_indices()` rather than renumbering existing items; subsequent additions reuse freed indices. Never assume indices equal `range(len(graph))` after deletions.
- **Payloads vs indices**: `predecessors(u)` / `successors(u)` return **node payloads**, whereas `predecessor_indices(u)` / `successor_indices(u)` / `neighbors(u)` return integer `NodeIndices`. `add_edge(u, v, edge)` always requires 3 arguments (payload included).

## Instructions

1. **Run offline preflight first**: execute `python3 scripts/preflight.py --json --project-dir .` to inspect Python/Rust toolchains, declared manifests (`pyproject.toml`, `requirements.txt`, `requirements-dev.txt`, `setup.cfg`, `Cargo.toml`), installed metadata versions, and visualization readiness. It performs zero network calls, zero subprocesses, zero mutations, rejects symlinks, and never reads `.env` or secret files.
2. **Choose the right track**:
   - Stay on Python `rustworkx` when orchestrating from Python/NumPy/Qiskit or migrating NetworkX scripts.
   - Move to Rust `rustworkx-core` when Python callback/FFI overhead dominates or the caller is already a Rust/petgraph crate.
   - Redirect immediately via [references/route-outs.md](references/route-outs.md) when the task is actually a knowledge graph, ontology, GraphRAG, LLM state graph, or diagramming request.
3. **Apply verified `0.18.1` API patterns**: follow [references/python-api-and-migration.md](references/python-api-and-migration.md), [references/rust-core-and-petgraph.md](references/rust-core-and-petgraph.md), and [references/algorithms-and-patterns.md](references/algorithms-and-patterns.md). Pre-allocate with `node_count_hint`/`edge_count_hint`, prefer batch loaders (`add_nodes_from`, `add_edges_from`, `extend_from_weighted_edge_list`), and in Rust import `rustworkx_core::petgraph` rather than pinning a mismatched `petgraph` version.
4. **Enforce security & data hygiene**:
   - Never deserialize untrusted graphs with `pickle.loads`; prefer `node_link_json`/`parse_node_link_json`/`from_node_link_json_file`, `write_graphml`/`read_graphml`, or `write_matrix_market`/`read_matrix_market`.
   - Sanitize untrusted labels/attributes before calling `rustworkx.visualization.graphviz_draw` (note upstream README typo `graphviz_drawer`), which invokes external Graphviz.
   - Review `Cargo.toml`, `build.rs`, and procedural macros before running `cargo build` or source wheel builds on untrusted repositories.
5. **Validate & benchmark**: verify parity against NetworkX when migrating, handle explicit exceptions (`DAGHasCycle`, `DAGWouldCycle`, `InvalidNode`, `NoEdgeBetweenNodes`, `NoPathFound`, `NegativeCycle`, `GraphNotBipartite`), and tune `parallel_threshold` / `RAYON_NUM_THREADS` using measured timings (route CLI benchmarking to `hyperfine-benchmarking`).

## References

- [references/python-api-and-migration.md](references/python-api-and-migration.md) — `PyGraph`/`PyDiGraph`/`PyDAG` index model, verified methods, NetworkX migration gotchas, exceptions, and visualization.
- [references/rust-core-and-petgraph.md](references/rust-core-and-petgraph.md) — `rustworkx-core` `0.18.1` crate setup, `petgraph` `0.8` re-export, module map, Cargo features note, and verified Rust signatures.
- [references/algorithms-and-patterns.md](references/algorithms-and-patterns.md) — categorized Python algorithm catalog, Rayon performance patterns, safe serialization I/O, and unreleased-`main` deltas.
- [references/route-outs.md](references/route-outs.md) — explicit route-out matrix pointing strictly to existing `jeo-skills` catalog slugs.
- [references/source.json](references/source.json) — pinned `Qiskit/rustworkx` `0.18.1` (`736a1bc382ef15a4c864b068d433436fb6dfaf5d`) metadata, official URLs, and 12 SHA-256 file digests.
- [evals/evals.json](evals/evals.json) — 6 authored evaluation prompts and deterministic assertions.
- [scripts/preflight.py](scripts/preflight.py) — offline, read-only, symlink-safe project and toolchain inspector.
