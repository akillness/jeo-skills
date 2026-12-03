# Upstream Provenance: `likec4/likec4`

- **Repository**: <https://github.com/likec4/likec4>
- **Pinned Commit**: `9c5d75f87bec9df87dd0ebb6001c3e8caae9c5a4` (`2026-11-29`)
- **License**: `MIT`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/likec4/likec4`
- Supported runtimes: node, npm
- Primary CLI packages: `npm install -D likec4` or `npx likec4`
- MCP server: `@likec4/mcp` for agent architecture queries

## Key Architecture & Concepts

- **Architecture-as-Code DSL**: Declarative model syntax (`.c4`/`.likec4`) defining custom element specifications, model hierarchies, relationships, and dynamic views.
- **Multi-target Rendering**: Generates interactive web viewers, PNG/SVG visual assets, D2 diagrams, and Mermaid markup from single-source-of-truth code definitions.
- **Code Generation & Embeds**: First-class compilation to typed React components and framework-agnostic webcomponents.
- **Safe Operation**: Verified offline preflight validation with SHA-256 integrity audits.
- **Boundaries**: Keep dev server daemons (`likec4 start`) bounded and never overwrite existing documentation assets without explicit approval.
