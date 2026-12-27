# Python API (`PyGraph`, `PyDiGraph`, `PyDAG`) and NetworkX Migration

All symbols below are verified against `Qiskit/rustworkx` release `0.18.1` (`736a1bc382ef15a4c864b068d433436fb6dfaf5d`).

## Graph Constructors and Defaults

From `src/graph.rs`, `src/digraph.rs`, `rustworkx/__init__.py`, and `rustworkx/rustworkx.pyi`:

| Class | Verified signature & defaults | Notes |
|-------|-------------------------------|-------|
| `PyGraph` | `PyGraph(multigraph=True, attrs=None, *, node_count_hint=None, edge_count_hint=None)` | Undirected graph backed by `StablePyGraph<Undirected>`. `multigraph` is immutable after init. |
| `PyDiGraph` | `PyDiGraph(check_cycle=False, multigraph=True, attrs=None, *, node_count_hint=None, edge_count_hint=None)` | Directed graph backed by `StablePyGraph<Directed>`. `check_cycle` can be toggled later as an attribute; `multigraph` is immutable. |
| `PyDAG` | Subclass/alias of `PyDiGraph` in `rustworkx/__init__.py` | Kept for backwards compatibility with pre-0.4.0 code; behaves identically to `PyDiGraph` (including `check_cycle=False` and `multigraph=True` defaults). |

Generic typing annotations are supported via `PyGraph[NodeData, EdgeData]` and `PyDiGraph[NodeData, EdgeData]` (with `py.typed` shipped in the wheel).

## Verified Core Methods

### Mutation & bulk construction
- Nodes: `add_node(obj)`, `add_nodes_from(obj_list) -> NodeIndices`, `remove_node(node)`, `remove_nodes_from(...)`, `remove_node_retain_edges(node, use_outgoing=..., condition=...)` (`PyDiGraph`).
- Edges: `add_edge(u, v, edge) -> int`, `add_edges_from(obj_list) -> list[int]`, `add_edges_from_no_data(obj_list) -> list[int]`, `extend_from_edge_list(edge_list)`, `extend_from_weighted_edge_list(edge_list)`, `update_edge(source, target, edge)`, `update_edge_by_index(edge_index, edge)`, `remove_edge(...)`, `remove_edge_from_index(...)`, `remove_edges_from(...)`.
- Directed DAG helpers (`PyDiGraph`/`PyDAG`): `add_child(parent, obj, edge) -> int`, `add_parent(child, obj, edge) -> int`.

### Inspection, lookup & subgraphing
- Indices and lists: `node_indices() -> NodeIndices`, `nodes()`, `edge_indices() -> EdgeIndices`, `edge_list() -> EdgeList`, `weighted_edge_list() -> WeightedEdgeList`, `edge_index_map() -> EdgeIndexMap`, `num_nodes()`, `num_edges()`, `has_node(...)`, `has_edge(...)`, `has_parallel_edges()`.
- Payloads: `graph[idx]` / `graph[idx] = value`, `get_node_data(node)`, `get_edge_data(node_a, node_b)`, `get_all_edge_data(node_a, node_b) -> list`, `get_edge_data_by_index(edge_index)`, `get_edge_endpoints_by_index(edge_index)`.
- Adjacency (`PyDiGraph`): `neighbors(node) -> NodeIndices`, `neighbors_undirected(node) -> NodeIndices`, `predecessors(node) -> list[NodeData]`, `predecessor_indices(node) -> NodeIndices`, `successors(node) -> list[NodeData]`, `successor_indices(node) -> NodeIndices`, `adj(node) -> dict[int, EdgeData]`, `adj_direction(node, direction)`.
- Filtering & conversion: `find_node_by_weight(obj) -> int | None`, `filter_nodes(fn) -> NodeIndices`, `filter_edges(fn) -> EdgeIndices`, `subgraph(nodes, preserve_attrs=...)`, `subgraph_with_nodemap(nodes, preserve_attrs=...) -> tuple[Graph, NodeMap]`, `to_directed()` (`PyGraph`), `to_undirected(multigraph=..., weight_combo_fn=...)` (`PyDiGraph`).

### Incremental Topological Sorting
`TopologicalSorter(dag, /, check_cycle=True, *, reverse=False, initial=None, check_args=True)` exposes:
- `is_active() -> bool`
- `get_ready() -> list[int]`
- `done(nodes: int | Sequence[int]) -> None`

`check_cycle` defaults to `True` at runtime; the `0.18.1` type stub omits the default, so type checkers may ask for it.

## NetworkX to Rustworkx Migration Pitfalls

| Area | NetworkX assumption | Rustworkx `0.18.1` reality |
|------|---------------------|---------------------------|
| Node IDs | Arbitrary hashable keys (`"A"`, tuples, objects) | Dense integer indices assigned by `add_node` / `add_nodes_from`; keep an external `key_to_idx: dict[K, int]` map to look up original keys. |
| Index stability | Keys never leave "holes" | Deleting a node or edge creates index holes; subsequent insertions reuse freed indices. Iterate `graph.node_indices()`, never `range(len(graph))`. |
| Multigraph default | `Graph()` / `DiGraph()` disallow parallel edges | `PyGraph()` / `PyDiGraph()` / `PyDAG()` default to `multigraph=True` (immutable after init). Pass `multigraph=False` to match simple NetworkX graphs. |
| `predecessors` / `successors` | Return neighbor node keys | On `PyDiGraph`/`PyDAG`, `predecessors(u)` and `successors(u)` return **node data payloads** (`list[_S]`). Use `predecessor_indices(u)` and `successor_indices(u)` for integer `NodeIndices`. |
| `add_edge` arity | `G.add_edge(u, v)` (optional attributes) | `graph.add_edge(u, v, edge)` always takes 3 positional arguments (pass `None` for unweighted edges, or use `add_edges_from_no_data` / `extend_from_edge_list`). |
| Missing/parallel edge lookup | `G.get_edge_data(u, v)` returns `None` or dict | `get_edge_data(u, v)` raises `NoEdgeBetweenNodes` when absent and returns only one of the parallel edges (do not rely on which) in a multigraph; use `get_all_edge_data(u, v)` or `get_edge_data_by_index(eidx)` for multigraphs. |
| Cycle checking | Checked post-hoc via `is_directed_acyclic_graph` | `check_cycle=True` checks every `add_edge` / batch edge add and slows down with graph size. Prefer `add_child`/`add_parent` when adding a new node plus edge, or validate once via `is_directed_acyclic_graph`. |
| Conversion helper | Manual node/edge copy | `networkx_converter(graph, keep_attributes=False)` requires NetworkX installed independently; preserves `is_directed()` and `is_multigraph()`. When `keep_attributes=True`, each node payload dict gets `"__networkx_node__": original_node`. |

## Clean-Room Migration Sketch

```python
import networkx as nx
import rustworkx as rx

def build_simple_digraph(edges: list[tuple[str, str, float]]) -> tuple[rx.PyDiGraph[str, float], dict[str, int]]:
    g: rx.PyDiGraph[str, float] = rx.PyDiGraph(multigraph=False)
    key_to_idx: dict[str, int] = {}
    for src, dst, weight in edges:
        if src not in key_to_idx:
            key_to_idx[src] = g.add_node(src)
        if dst not in key_to_idx:
            key_to_idx[dst] = g.add_node(dst)
        g.add_edge(key_to_idx[src], key_to_idx[dst], weight)
    return g, key_to_idx

# Or convert an existing NetworkX graph:
# rx_g = rx.networkx_converter(nx_g, keep_attributes=True)
```

## Verified Exceptions

From `rustworkx/__init__.pyi`:
`DAGHasCycle`, `DAGWouldCycle`, `InvalidNode`, `NoEdgeBetweenNodes`, `NoPathFound`, `NoSuitableNeighbors`, `NullGraph`, `NegativeCycle`, `JSONSerializationError`, `JSONDeserializationError`, `FailedToConverge`, `InvalidMapping`, `GraphNotBipartite`.

## Visualization

`rustworkx.visualization` exports exactly two functions (`rustworkx/visualization/__init__.py`):
- `mpl_draw` — requires optional `matplotlib>=3.0` (`pip install 'rustworkx[mpl]'`).
- `graphviz_draw` — requires optional `pillow>=5.4` (`pip install 'rustworkx[graphviz]'`) plus system Graphviz binaries. Note: the upstream `0.18.1` `README.md` contains a typo referring to `graphviz_drawer`; the actual exported symbol is `graphviz_draw`. Sanitize untrusted node/edge attributes before passing them to Graphviz.
