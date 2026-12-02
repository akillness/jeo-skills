---
name: keploy
description: >
  Operate keploy/keploy, an open-source testing platform that generates automated API tests and data mocks directly from real network traffic. Use when capturing production/staging HTTP, gRPC, and SQL interactions to create hermetic, zero-maintenance integration test suites and isolated sandbox mocks for microservices. Do not use for unit test mocking of pure functions. Triggers on: keploy, traffic to tests, api test generator, automated e2e tests, mock network traffic, zero code testing, regression sandbox.
allowed-tools: Read Glob Grep Bash
compatibility: Verified offline preflight in Python 3.10+. Operates alongside Claude Code, Codex, and modern AI coding agent harnesses.
license: Apache-2.0
metadata:
  version: "1.0.0"
  source: https://github.com/keploy/keploy
  upstream_commit: a13830f7bf5685e4265b04bf2ecaee931e3717d0
  pinned_at: "2026-12-02"
---
# Keploy (`keploy/keploy`)

Source-pinned operator guide for `keploy/keploy` (Apache-2.0), providing verified instructions and offline preflight validation.

## When to use this skill

- Operate keploy/keploy, an open-source testing platform that generates automated API tests and data mocks directly from real network traffic. Use when capturing production/staging HTTP, gRPC, and SQL interactions to create hermetic, zero-maintenance integration test suites and isolated sandbox mocks for microservices. Do not use for unit test mocking of pure functions. Triggers on: keploy, traffic to tests, api test generator, automated e2e tests, mock network traffic, zero code testing, regression sandbox.
- Triggers on: keploy, api-testing, traffic-recording, mock-generation, integration-testing, e2e-testing, sandbox-testing.
- Boundary: Gate all mutating system commands, network egress, and irreversible file removals with user confirmation.

## Instructions

1. **Run offline preflight first: `python3 scripts/preflight.py --json`**
2. **Install Keploy binary via curl installer or Docker container: `curl --silent -O -L https://keploy.io/install.sh && bash install.sh`**
3. **Record real traffic: `keploy record -c "<app_startup_command>"`**
4. **Test recorded traffic in isolated sandbox: `keploy test -c "<app_startup_command>"`**
5. **Gate production traffic recording to ensure sensitive PII or credentials are scrubbed via test config masks**

## References

- Pinned upstream summary and concepts: [references/upstream.md](references/upstream.md)
- Pinned source provenance and file digests: [references/source.json](references/source.json)
- Offline manifest preflight helper: [scripts/preflight.py](scripts/preflight.py)
- Eval suite: [evals/evals.json](evals/evals.json)
