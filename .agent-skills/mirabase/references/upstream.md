# Upstream Provenance: `mirabase/mirabase`

- **Repository**: <https://github.com/mirabase/mirabase>
- **Pinned Commit**: `a51800d11944ee7afeca0238a9fc394b196a8b82` (`2026-12-13`)
- **License**: `Apache-2.0`
- **Primary Interface**: `hybrid`

## Installation & Setup Channels

- Repository: `git clone https://github.com/mirabase/mirabase.git`
- Packages & releases (`v0.11.4`): `@mirabase/sdk`, `mirabase-*.whl`, `mirabase_*` binaries with `SHA256SUMS`
- Self-host Compose & docs: `compose.quickstart.yml`, `compose.gpu.yml`, `AGENTS.md`, `SECURITY.md`, `architecture.modules.json`

## Key Architecture & Concepts

- **Agentic Dropbox ('Files in, memory out')**: Shared file + knowledge + persistent memory substrate where humans and multiple agents collaborate with scoped context.
- **Multi-Runtime Tooling**: Ships `@mirabase/sdk`, Python wheel, multi-arch CLI binaries, Docker Compose stacks, and an MCP server.
- **Security & Scoping**: Documents isolation, threat boundaries, and OpenSSF/SHA256SUMS release verification (`SECURITY.md`).
- **Boundaries**: Route local Obsidian/Markdown second-brain vaults to `obsidian-second-brain` / `llm-wiki` and local semantic search to `memsearch` / `zvec-grep`.
