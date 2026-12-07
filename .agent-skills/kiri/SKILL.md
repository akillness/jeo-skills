---
name: kiri
description: >
  Operate libracoder/kiri, a lightweight Rust container runtime for macOS, Windows, and Linux that replaces Docker Desktop while staying compatible with the `docker` CLI, Compose, and buildx. Use when installing or configuring Kiri (`kiri setup`), switching Docker contexts (`docker --context kiri` / `docker context use kiri`), running containers with `.kiri.local` hostnames, starting single-node Kubernetes (`kiri k8s start`), managing Linux VMs (`kiri machine`), or migrating from Docker Desktop/OrbStack (`kiri import`). Do not use unofficial zero-code forks or Windows .exe impersonators (e.g., `scarletdonorhovel/kiri-agent-extended`). Triggers on: kiri, libracoder kiri, runkiri, kiri container runtime, docker context kiri, kiri k8s, kiri machine.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Official Rust container runtime (`libracoder/kiri`) for macOS, Windows, and Linux.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/libracoder/kiri
  upstream_commit: 48cda3c8fcb388d2b3845f89d53511aa459a8712
  pinned_at: "2026-12-07"
---
# Kiri (`libracoder/kiri`)

Source-pinned operator guide for `libracoder/kiri` (Apache-2.0), providing verified setup workflows, safety boundaries, and offline manifest preflight checks.

## When to use this skill

- Operate libracoder/kiri, a lightweight Rust container runtime for macOS, Windows, and Linux that replaces Docker Desktop while staying compatible with the `docker` CLI, Compose, and buildx. Use when installing or configuring Kiri (`kiri setup`), switching Docker contexts (`docker --context kiri` / `docker context use kiri`), running containers with `.kiri.local` hostnames, starting single-node Kubernetes (`kiri k8s start`), managing Linux VMs (`kiri machine`), or migrating from Docker Desktop/OrbStack (`kiri import`). Do not use unofficial zero-code forks or Windows .exe impersonators (e.g., `scarletdonorhovel/kiri-agent-extended`). Triggers on: kiri, libracoder kiri, runkiri, kiri container runtime, docker context kiri, kiri k8s, kiri machine.
- Boundary: Use ONLY official `libracoder/kiri` channels (`runkiri.com` / Homebrew tap `libracoder/kiri/kiri`); NEVER download binaries from unofficial impersonator repos such as `scarletdonorhovel/kiri-agent-extended`. Gate daemon installs, `docker context use`, `kiri import`, and container/VM lifecycle mutations with user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Verify provenance against official `libracoder/kiri` before installing; reject unofficial Windows `.exe` impersonator repos**
3. **Install desktop or headless runtime via official Homebrew formula (`brew install libracoder/kiri/kiri`) or verified `runkiri.com` releases**
4. **Initialize daemon and verify container execution non-destructively: `docker --context kiri run --rm alpine echo hello`**
5. **Optionally switch default context (`docker context use kiri`), run Compose (`kiri compose up -d`), start single-node K8s (`kiri k8s start`), or create Linux VMs (`kiri machine create`)**
6. **When migrating from Docker Desktop or OrbStack, preview scope before running `kiri import`**
7. **Gate daemon service installation, global Docker context switches, and container/VM mutations with explicit user confirmation**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
