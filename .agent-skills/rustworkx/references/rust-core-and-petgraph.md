# Rust `rustworkx-core` Crate and `petgraph` Interop

All crate metadata, module names, and signatures below are verified against `Qiskit/rustworkx` release `0.18.1` (`736a1bc382ef15a4c864b068d433436fb6dfaf5d`).

## Crate Setup & Version Constraints

- **Crate**: `rustworkx-core = "0.18.1"` (`Apache-2.0`, [crates.io/crates/rustworkx-core](https://crates.io/crates/rustworkx-core)).
- **Toolchain**: Rust `edition = "2024"`, MSRV `1.85` (workspace `Cargo.toml`).
- **`petgraph` re-export**: `rustworkx-core` depends on `petgraph = "0.8"` and re-exports it directly (`pub use petgraph;`). Import `rustworkx_core::petgraph` so graph types and trait bounds match the exact version expected by `rustworkx-core` without duplicate-crate mismatches.
- **Cargo features at `0.18.1`**: `rustworkx-core 0.18.1` defines **no optional Cargo features** (`features = {}` in both `rustworkx-core/Cargo.toml` and crates.io metadata). Note that unreleased `main` post-`0.18.1` adds `serde = ["petgraph/serde-1"]`, which is **not** available in `0.18.1`.
- **Public dependency ranges**: `ndarray >=0.16.1,<0.18` (with `rayon`) and `hashbrown >=0.15,<0.18` (with `rayon`); `dictmap::DictMap` uses `indexmap::IndexMap` with `foldhash::fast::RandomState`.

## Module Map (`rustworkx-core/src/lib.rs`)

Top-level type alias: `pub type Result<T, E = Infallible> = core::result::Result<T, E>;`

| Module | Representative verified public items (`0.18.1`) |
|--------|-------------------------------------------------|
| `bipartite_coloring` | `bipartite_edge_color`, `GraphNotBipartite` |
| `centrality` | `betweenness_centrality`, `edge_betweenness_centrality`, `degree_centrality`, `eigenvector_centrality`, `katz_centrality`, `closeness_centrality`, `newman_weighted_closeness_centrality`, `group_degree_centrality`, `group_closeness_centrality`, `group_betweenness_centrality` |
| `coloring` | `two_color`, `ColoringStrategy`, `greedy_node_color`, `greedy_node_color_with_preset_colors`, `greedy_node_color_with_coloring_strategy`, `greedy_edge_color`, `greedy_edge_color_with_coloring_strategy`, `misra_gries_edge_color` |
| `connectivity` | `connected_components`, `number_connected_components`, `bfs_undirected`, `articulation_points`, `bridges`, `chain_decomposition`, `core_number`, `cycle_basis`, `find_cycle`, `isolates`, `johnson_simple_cycles`, `SimpleCycleIter`, `stoer_wagner_min_cut`, `all_simple_paths_multiple_targets`, `longest_simple_path_multiple_targets` |
| `dag_algo` | `longest_path`, `longest_path_length`, `lexicographical_topological_sort`, `TopologicalSortError`, `layers`, `collect_runs`, `collect_bicolor_runs`, `traversal_directions` |
| `dictmap` | `DictMap<K, V>`, `InitWithHasher` |
| `distancemap` | `DistanceMap` |
| `err` | `ContractError`, `ContractSimpleError`, `LayersError` |
| `generators` | `complete_graph`, `cycle_graph`, `path_graph`, `star_graph`, `grid_graph`, `barbell_graph`, `binomial_tree_graph`, `dorogovtsev_goltsev_mendes_graph`, `full_rary_tree_graph`, `heavy_hex_graph`, `heavy_square_graph`, `hexagonal_lattice_graph`, `hexagonal_lattice_graph_weighted`, `karate_club_graph`, `lollipop_graph`, `petersen_graph`, `barabasi_albert_graph`, `gnm_random_graph`, `gnp_random_graph`, `hyperbolic_random_graph`, `random_bipartite_graph`, `random_geometric_graph`, `random_regular_graph`, `sbm_random_graph`, `InvalidInputError` |
| `geometry` | `lp_distance`, `euclidean_distance`, `maximum_distance`, `angular_distance`, `polar_hyperbolic_distance`, `hyperboloid_hyperbolic_distance`, `greedy_routing`, `greedy_routing_success_rate` |
| `graph_ext` | `ContractNodesDirected`, `ContractNodesSimpleDirected`, `ContractNodesUndirected`, `ContractNodesSimpleUndirected`, `can_contract`, `HasParallelEdgesDirected`, `HasParallelEdgesUndirected`, `NodeRemovable`, `EdgeRemovable`, `EdgeFindable` |
| `line_graph` | `line_graph` |
| `max_weight_matching` | `max_weight_matching` |
| `planar` | `is_planar` |
| `shortest_path` | `dijkstra`, `astar`, `bellman_ford`, `negative_cycle_finder`, `all_shortest_paths`, `single_source_all_shortest_paths`, `k_shortest_path`, `distance_matrix` |
| `steiner_tree` | `metric_closure`, `SteinerTreeResult`, `steiner_tree` |
| `token_swapper` | `token_swapper`, `MapNotPossible` |
| `transitivity` | `graph_transitivity`, `digraph_transitivity` |
| `traversal` | `breadth_first_search`, `BfsEvent`, `bfs_layers`, `bfs_successors`, `bfs_predecessors`, `depth_first_search`, `DfsEvent`, `dfs_edges`, `dijkstra_search`, `DijkstraEvent`, `ancestors`, `descendants`, `generate_random_path` |
| `utils` | `pairwise` |

## Verified Signature Reference & Clean-Room Example

```rust
use rustworkx_core::centrality::betweenness_centrality;
use rustworkx_core::dictmap::{DictMap, InitWithHasher};
use rustworkx_core::graph_ext::ContractNodesDirected;
use rustworkx_core::petgraph::graph::{NodeIndex, UnGraph};
use rustworkx_core::petgraph::stable_graph::StableDiGraph;
use rustworkx_core::shortest_path::dijkstra;
use rustworkx_core::Result;

fn sample() -> Result<()> {
    let mut g = UnGraph::<&str, f64>::new_undirected();
    let a = g.add_node("a");
    let b = g.add_node("b");
    let c = g.add_node("c");
    g.extend_with_edges([(a, b, 1.5), (b, c, 2.0), (a, c, 5.0)]);

    // betweenness_centrality(graph, include_endpoints, normalized, parallel_threshold)
    let _scores: Vec<Option<f64>> = betweenness_centrality(&g, true, true, 200);

    // dijkstra(graph, start, goal, edge_cost, path)
    let mut paths: DictMap<NodeIndex, Vec<NodeIndex>> = DictMap::new();
    let _dists: DictMap<NodeIndex, f64> = dijkstra(&g, a, Some(c), |e| -> Result<f64> { Ok(*e.weight()) }, Some(&mut paths))?;

    // Extension trait on petgraph StableDiGraph
    let mut dag: StableDiGraph<&str, usize> = StableDiGraph::default();
    let _merged = dag.contract_nodes([], "root", true).unwrap();
    Ok(())
}
```

Key verified parameter orders:
- `betweenness_centrality(graph, include_endpoints: bool, normalized: bool, parallel_threshold: usize) -> Vec<Option<f64>>` (note: **opposite** boolean order vs Python `betweenness_centrality(graph, normalized=True, endpoints=False, parallel_threshold=50)`!).
- `dijkstra(graph, start, goal: Option<G::NodeId>, edge_cost, path: Option<&mut DictMap<G::NodeId, Vec<G::NodeId>>>) -> Result<S, E>`
- `astar(graph, start, is_goal, edge_cost, estimate_cost) -> Result<AstarOutput<K, G::NodeId>, E>`
- `bellman_ford(graph, start, edge_cost, path: Option<&mut DictMap<G::NodeId, Vec<G::NodeId>>>) -> Result<Option<S>, E>` (returns `Ok(None)` on negative cycle).
- `dag_algo::lexicographical_topological_sort(dag, key, reverse: bool, initial: Option<&[G::NodeId]>) -> Result<Vec<G::NodeId>, TopologicalSortError<E>>`
- `max_weight_matching(graph, max_cardinality: bool, weight_fn: FnMut(G::EdgeRef) -> Result<i128, E>, verify_optimum_flag: bool) -> Result<HashSet<(usize, usize)>, E>`

## Safety & Build Hygiene

Cargo builds execute arbitrary host code via `build.rs` scripts and procedural macros. Inspect `Cargo.toml`, lockfiles, and untrusted crates before approving `cargo check` / `cargo build` / `cargo run`. For porting Python hot functions or whole apps into Rust outside `rustworkx-core`, route to `fast-anything` or `rust-anything`.
