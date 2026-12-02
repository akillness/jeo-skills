# Upstream Provenance: `keploy/keploy`

- **Repository**: <https://github.com/keploy/keploy>
- **Pinned Commit**: `a13830f7bf5685e4265b04bf2ecaee931e3717d0` (`2026-12-02`)
- **License**: `Apache-2.0`
- **Primary Interface**: `cli`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/keploy/keploy`
- Supported runtimes: go, docker
- Primary target: Claude Code, Codex, and MCP agent environments

## Key Architecture & Concepts

- **Focus**: Operate keploy/keploy, an open-source testing platform that generates automated API tests and data mocks directly from real network traffic. Use when capturing production/staging HTTP, gRPC, and SQL interactions to create hermetic, zero-maintenance integration test suites and isolated sandbox mocks for microservices. Do not use for unit test mocking of pure functions. Triggers on: keploy, traffic to tests, api test generator, automated e2e tests, mock network traffic, zero code testing, regression sandbox.
- **Safe Operation**: Verified offline preflight validation with SHA-256 integrity audits.
- **Boundaries**: Strictly gate external network execution, privilege escalation, or destructive deletion.
