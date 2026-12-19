# Curated Game Design, Level, Architecture & Research References

Offline-usable indexes for pathfinding, Tiled exports, architecture patterns, postmortems, GDC talks, and game jam scoping. Ground insights as falsifiable hypotheses before committing production scope.

## Resource & License Gate Summary

| Resource | URL | Primary Scope | License / Usage Gate |
| --- | --- | --- | --- |
| Red Blob Games | <https://www.redblobgames.com> | Interactive guides on pathfinding (BFS, Dijkstra, A*, flow fields), hex grids, FOV, and procedural maps. | Articles and diagrams are copyrighted. Inspect individual code samples for their stated license (many snippets are CC0 or Apache-2.0) and reimplement cleanly in your engine. |
| Tiled Map Editor (`mapeditor.org`) | <https://www.mapeditor.org> | Open-source 2D level editor supporting orthogonal, isometric, staggered, and hexagonal maps (TMX/TSX/JSON). | Editor is GPLv2+; **your authored `.tmx`/`.tsx`/`.tmj`/`.tsj` map files belong to you**. Check the license of any third-party runtime map loader/parser separately. |
| Game Programming Patterns | <https://gameprogrammingpatterns.com> | Free online book by Robert Nystrom covering 19 foundational game architecture patterns. | Book prose is copyrighted; companion code snippets are MIT-style. Adapt idioms to your engine rather than blindly copying architecture templates. |
| Game Developer | <https://www.gamedeveloper.com> | Industry articles and developer postmortems (search `"postmortem"` for what went right / wrong analyses). | Editorial text is copyrighted. Extract testable lessons and cite title, author, and publication date. |
| GDC Vault (Free) | <https://www.gdcvault.com/free> | Free GDC talks covering design, engineering, art, audio, UX, production, and indie postmortems. | Videos and slides are copyrighted. Summarize principles and cite speaker, talk title, and year. |
| itch.io Game Jams | <https://itch.io/jams> | Recurring and themed game jams for rapid prototyping, constraint testing, and vertical-slice scoping. | Verify each jam's rules individually: team size, pre-made assets, engine constraints, AI disclosure policy, and IP/submission ownership. |

## Offline Game Programming Patterns Selection Index (19 Patterns)

From Robert Nystrom's *Game Programming Patterns* (`gameprogrammingpatterns.com`). Pick the simplest pattern that solves a measured coupling or performance problem.

| Section | Pattern | Problem It Solves | Common Pitfall |
| --- | --- | --- | --- |
| Design Patterns Revisited | **Command** | Encapsulate actions as objects (rebinding, undo/redo, AI input parity, replays). | Over-allocating command objects per frame instead of pooling/reusing. |
| Design Patterns Revisited | **Flyweight** | Share immutable heavy data (meshes, tile defs, stats) across many instances. | Mutating shared flyweight state and leaking changes across entities. |
| Design Patterns Revisited | **Observer** | Decouple event producers (damage, score) from consumers (HUD, audio, achievements). | Dangling listeners, memory leaks, or hidden synchronous execution chains. |
| Design Patterns Revisited | **Prototype** | Spawn variants by cloning configured templates or JSON archetypes. | Shallow-copying mutable nested references accidentally. |
| Design Patterns Revisited | **Singleton** | Enforce a single global instance with convenient access. | Hidden global coupling, hard test isolation, and fragile init order; prefer explicit injection or Service Locator when scoped. |
| Design Patterns Revisited | **State** | Model mutually exclusive entity states with clean enter/exit transitions (FSM, hierarchical, pushdown). | Combinatorial state explosion when orthogonal states belong in parallel machines. |
| Sequencing Patterns | **Double Buffer** | Prevent tearing or order-dependent read/write glitches within a simulation step. | Doubling memory on huge buffers or forgetting to swap/clear the write buffer. |
| Sequencing Patterns | **Game Loop** | Decouple simulation progression from processor speed (fixed timestep + render interpolation). | Spiral of death without clamping frame `dt` accumulator. |
| Sequencing Patterns | **Update Method** | Advance independent objects each frame by a uniform `update(dt)` contract. | Hidden inter-entity update-order bugs; pair with explicit phases or Double Buffer. |
| Behavioral Patterns | **Bytecode** | Encode designer-tunable behaviors/spells as sandboxed VM instructions for safe iteration. | Debugging complexity and building a full language when simple data tables suffice. |
| Behavioral Patterns | **Subclass Sandbox** | Base class exposes safe primitive operations so subclasses define varied behaviors safely. | Base class bloating into a kitchen-sink god object. |
| Behavioral Patterns | **Type Object** | Define breeds/item classes as data assets instead of hard-coded class hierarchies. | Losing type-specific behavior hooks when data alone can no longer express edge cases. |
| Decoupling Patterns | **Component** | Split monolithic entities into reusable domain slices (physics, rendering, AI, input). | Tight cross-component spaghetti or cache misses without structured ECS/data layout. |
| Decoupling Patterns | **Event Queue** | Decouple *when* an event is raised from *when* it is processed (audio mixing, network, UI batches). | Unbounded queue growth, feedback loops, or stale references at dequeue time. |
| Decoupling Patterns | **Service Locator** | Provide global access to swappable services (audio, logging, analytics) without compile-time coupling. | Masking missing dependencies via hidden null/fallback services during debugging. |
| Optimization Patterns | **Data Locality** | Store hot per-frame data contiguously in arrays to avoid CPU cache misses. | Optimizing cold/rarely-run code before profiling real frame bottlenecks. |
| Optimization Patterns | **Dirty Flag** | Defer expensive derived recalculations (transforms, UI layout, meshes) until inputs change. | Forgetting to mark dirty on an indirect mutation, causing stale runtime state. |
| Optimization Patterns | **Object Pool** | Reuse fixed-capacity allocations (bullets, particles, VFX) to prevent GC/allocator spikes. | Stale state left over from prior use; always reset fields explicitly on acquire/release. |
| Optimization Patterns | **Spatial Partition** | Avoid `O(n^2)` proximity checks via grids, quadtrees, BVH, or spatial hashes. | Overhead dominating when entity counts are tiny or all objects move every tick. |

## Offline Pathfinding, Grids & Procedural Maps Quick Selector (`redblobgames.com`)

| Scenario | Algorithm / Representation | Why It Fits |
| --- | --- | --- |
| Unweighted grid, uniform step cost | **BFS** (Breadth-First Search) | Shortest path guaranteed; trivial queue implementation. |
| Weighted terrain (mud, roads, slopes) | **Dijkstra / Uniform Cost Search** | Guarantees optimal cost across variable traversal weights; also computes multi-target distance maps. |
| Single agent → single goal with cost estimate | **A\*** | Uses admissible heuristic (Manhattan for 4-dir, Chebyshev/Octile for 8-dir, cube distance for hex) to explore far fewer nodes than Dijkstra. |
| Many agents → shared target / tower defense / RTS | **Flow Field** (Dijkstra map + gradient vectors) | One search shared by hundreds of agents; cheap local vector lookup per unit. |
| Hexagonal boards or tactics grids | **Cube `(q, r, s)` / Axial `(q, r)` coordinates** (`q + r + s = 0`) | Uniform neighbor deltas, exact distance math, clean ring/spiral traversal without odd/even row hacks. |
| Continuous 3D terrain / complex obstacles | Route to `recast-navigation` | Dedicated 3D NavMesh baking and Detour queries outperform dense 2D grids. |
| Line-of-sight / soft visibility shading | Route to `implement-fog-of-war` | Wall-aware perception masks and smoothing belong in dedicated visibility systems. |

## Offline Tiled (`mapeditor.org`) Export & Integration Checklist

- [ ] **Choose canonical export format early**: Prefer JSON (`.tmj` / `.tsj`) for web, Phaser, and custom pipelines; verify importer plugin compatibility before relying on XML `.tmx`/`.tsx` in Godot or Unity.
- [ ] **Decide external vs embedded tilesets**: Keep shared tilesets external (`.tsj` / `.tsx`) so multiple levels stay synchronized; embed only single-map prototypes.
- [ ] **Handle GID transform flags**: Mask out the top 3 bits of raw tile GIDs (horizontal flip, vertical flip, diagonal flip/rotation) before subtracting `firstgid` to index tileset graphics.
- [ ] **Separate visual vs gameplay layers**: Put tile rendering on Tile Layers and collisions, spawn points, patrol paths, and triggers on typed Object Layers with explicit custom properties.
- [ ] **Prevent seam/bleed artifacts**: Add 1–2 px tile extrusion/margin padding in tileset atlases and test at non-integer zoom and fractional camera scroll.
- [ ] **Standardize origin & commit sources**: Document tile anchor origin (top-left vs bottom-left) across editor and renderer; commit source `.tmx`/`.tsx` files alongside exported artifacts.

## Offline Postmortem, GDC Talk & Game Jam Scoping Protocol

### Turning Postmortems & GDC Talks into Testable Hypotheses
1. Capture the exact **source citation** (title, author/speaker, year, URL).
2. Translate the anecdote into a **causal chain** (`practice -> dynamic -> observed outcome`) aligned with `game-design-theory`.
3. State **genre/team/market boundary conditions** (what differs between that studio's context and yours).
4. Write one **falsifier** before adopting the practice on your project.

### 48 h / 72 h Game Jam Scope Box (`itch.io/jams`)
- [ ] **One core verb + one win/lose loop**: Cut secondary systems (crafting, skill trees, multiplayer, full menus) on hour 0.
- [ ] **Greybox playable loop by hour 8** (48 h) / **hour 12** (72 h): prove controls, objective, and restart flow before art polish.
- [ ] **Feature freeze at 60% time remaining**: remaining 40% is content tuning, feel/audio pass, onboarding clarity, and bug fixes.
- [ ] **Reserve the final 20% for playtesting & packaging**: run a clean build download test, verify browser/OS controls, write concise store copy, add screenshots/GIF, and confirm jam rule compliance (assets, team, AI disclosure).
