# Upstream Provenance: `wrong-nebula/sculta`

- **Repository**: <https://github.com/wrong-nebula/sculta>
- **Pinned Commit**: `c2d1aa94b5be42c4445678d0114efd30eaaed51a` (`2026-12-07`)
- **License**: `GPL-3.0`
- **Primary Interface**: `mcp`

## Installation & Setup Channels

- npm / WASM CLI & JS/TS package: `npm install sculta-3d` or `npx -y sculta-3d eval --strict --out part.glb script.sculta`
- MCP server (4 tools: `eval`, `inspect`, `tx`, `export`): `npx -y -p sculta-3d sculta-mcp`
- Native Rust binary (~1.7–1.8 MB): `git clone https://github.com/wrong-nebula/sculta.git && cargo build --release`
- Optional HTTP/1.1 worker crate (`< 5 MB` `FROM scratch` container): `cargo build --release -p sculta-server`

## Key Architecture & Concepts

- **Declarative `Sculta-Pipe` Language**: Chain primitives and ops (`box | bevel | shell | cut`) with semantic selectors (`vertical`, `top_rim`, `bottom_rim`, `outer_rim`, `top`, `sides`) and relational constraints (`on(base)`, `align(...)`, `clearance(a, b)`, `section(part, z)`), plus `sculta spec --gbnf` constrained-decoding grammar.
- **Pure-Rust Polyhedral & B-Rep Kernel**: Watertight double-precision meshes, BVH-localized CSG booleans, QEM decimation, and exact analytic ISO 10303-21 `.step` AP214 lifting alongside `.glb`, `.3mf`, `.stl`, `.obj`, `.svg`, and `.png`.
- **Zero-GPU Rendering & Craftsmanship Lint**: Built-in 4-view (`quad`) studio PNG renderer, 1200x900 dimensioned SVG blueprint generator (`sculta draw`), geometric feature extraction (`sculta inspect`), and assembly contact graph diagnostics (`sculta lint --json`).
- **Boundaries**: Route live Blender GUI/Cycles/Eevee session work to `rust-blender-mcp` or `blender-mcp`; gate npm/cargo installs, MCP registration, and `sculta-server` daemons with explicit confirmation.
