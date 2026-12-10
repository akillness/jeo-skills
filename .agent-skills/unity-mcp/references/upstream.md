# Upstream Provenance: `CoplayDev/unity-mcp`

- **Repository**: <https://github.com/CoplayDev/unity-mcp>
- **Pinned Commit**: `19b66ecef4ac3a9be22a7a62ea21accb975c39e7` (`2026-11-17`)
- **License**: `MIT`
- **Primary Interface**: `mcp`

## Installation & Setup Channels

- Unity Package Manager Git URL: `https://github.com/CoplayDev/unity-mcp.git?path=/MCPForUnity#main`
- OpenUPM CLI: `openupm add com.coplaydev.unity-mcp`
- Client setup inside Unity Editor: `Window -> MCP for Unity -> Configure All Detected Clients`

## Key Architecture & Concepts

- **50 Live Editor MCP Tools**: Drives scenes, GameObjects, C# script edits, asset management, Test Runner, profiler, and builds inside Unity 2021.3 LTS-6.x.
- **Tool Groups & Roslyn Validation**: Scopes active tool groups and validates generated C# before Unity domain reload; supports multi-instance routing and remote server auth.
- **Boundaries**: Route headless Unity CLI / UPM operations to `unity-cli` or `unity-skills`; gate UPM installs, client config writes, remote exposure, and live scene edits with user confirmation.
