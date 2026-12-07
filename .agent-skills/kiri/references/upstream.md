# Upstream Provenance: `libracoder/kiri`

- **Repository**: <https://github.com/libracoder/kiri>
- **Pinned Commit**: `48cda3c8fcb388d2b3845f89d53511aa459a8712` (`2026-12-07`)
- **License**: `Apache-2.0`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/libracoder/kiri.git` (Apache-2.0, Rust workspace)
- macOS desktop cask: `brew install --cask libracoder/kiri/kiri`
- macOS headless CLI + daemon: `brew install libracoder/kiri/kiri && brew services start kiri && kiri setup`
- Supported runtimes/tools: docker, brew

## Key Architecture & Concepts

- **Drop-In Docker Context Compatibility**: Works seamlessly with existing `docker`, `docker compose`, and `buildx` workflows via `docker --context kiri` or `kiri run`/`kiri compose`.
- **Automatic `.kiri.local` Routing**: Published container services are reachable directly via `http://<container>.kiri.local`.
- **Integrated Kubernetes & Linux VMs**: Spin up single-node clusters (`kiri k8s start`) and disposable Linux machines (`kiri machine create dev --distro ubuntu`).
- **Supply-Chain Provenance Guard**: Verified against official `libracoder/kiri` (Apache-2.0, 16K+ stars, Rust). Explicitly rejects zero-code impersonators claiming to be a Kiri AI agent fork.
- **Safe Operation**: Verified offline preflight validation (`scripts/preflight.py --json`) with SHA-256 file integrity digests; no upstream code is vendored.
- **Boundaries**: Use ONLY official `libracoder/kiri` channels (`runkiri.com` / Homebrew tap `libracoder/kiri/kiri`); NEVER download binaries from unofficial impersonator repos such as `scarletdonorhovel/kiri-agent-extended`. Gate daemon installs, `docker context use`, `kiri import`, and container/VM lifecycle mutations with user confirmation.
