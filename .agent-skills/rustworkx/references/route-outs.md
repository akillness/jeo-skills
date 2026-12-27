# Route-Outs to Existing `jeo-skills` Catalog Skills

Use `rustworkx` strictly for in-memory general-purpose graph/DAG data structures, NetworkX migration, and `rustworkx-core`/`petgraph` graph algorithms. Redirect adjacent graph-shaped workloads to these verified existing catalog skills:

| Workload | Route to skill slug(s) | Why not `rustworkx` |
|----------|------------------------|---------------------|
| Local codebase knowledge graphs (`graph.json`, `GRAPH_REPORT.md`, MCP) | `graphify`, `codebase-memory-mcp`, `codeflow` | Code indexing, AST extraction, and repo maps live outside general-purpose graph algorithm libraries. |
| Shared enterprise / cross-repo code graphs | `spannercg`, `codekb` | Managed multi-repo code-graph platforms with their own CLI/MCP servers. |
| RDF/OWL ontologies, SHACL validation, SPARQL archives | `open-ontologies`, `auto-ontology`, `ontology-anything`, `ontology-playground`, `unity-ontology`, `orionbelt-ontology-builder`, `rete` | Semantic schemas, ontology governance, and RDF reasoning are distinct from numeric/topological graph algorithms. |
| GraphRAG, entity extraction, and company knowledge stores | `semantica`, `agentic-graphrag-blueprint`, `helix-foundry` | End-to-end document ingestion, LLM extraction, and RAG retrieval pipelines. |
| Stateful LLM agent workflow graphs (`StateGraph`) | `langgraph-fundamentals` | Orchestrates LLM tool loops, checkpoints, and human-in-the-loop state rather than combinatorial graph theory. |
| Visual architecture & editable static diagrams | `diagram-design`, `drawio`, `likec4` | Generates branded diagrams, `.drawio` files, or C4 models rather than computing graph metrics. |
| Porting slow Python hot loops or codebases to Rust / finding Rust apps | `fast-anything`, `rust-anything`, `rustyard` | General Python-to-Rust acceleration, full codebase rewrites, or Rust app discovery. |
| Tabular EDA, scientific domain skill packs, and profiling/benchmarks | `data-analysis`, `scientific-agent-skills`, `performance-optimization`, `hyperfine-benchmarking` | Broader dataset reporting, K-Dense domain routing, or measurement-led profiling/CLI benchmarking. |
