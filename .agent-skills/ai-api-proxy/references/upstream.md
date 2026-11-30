# Upstream Provenance: `MathewJames044/ai-api-proxy`

- **Repository**: <https://github.com/MathewJames044/ai-api-proxy>
- **Pinned Commit**: `d02637affd03b44ac955f071ac8dfc2240405cda` (`2026-11-30`)
- **License**: `NOASSERTION`
- **Primary Interface**: `desktop`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/MathewJames044/ai-api-proxy`
- Check out pinned revision: `git checkout d02637affd03b44ac955f071ac8dfc2240405cda`
- Required tools: powershell

## Key Architecture & Concepts

- **Core Capability**: Operate MathewJames044/ai-api-proxy, a Windows desktop utility that consolidates requests to multiple AI model providers behind one standardized OpenAI-compatible endpoint with routing and provider configuration. Use when unifying multi-provider model requests on Windows, testing provider failover, or inspecting routed request/response logs. Do not use for production multi-cloud gateway deployment or Kubernetes LLM routing (route to amrouter or cloud-data). Triggers on: ai-api-proxy, multi-model router, unified ai endpoint, powershell ai proxy, MathewJames044.
- **Environment Prerequisites**: Windows desktop with PowerShell 5.1+ / PowerShell Core. Preflight runs offline in Python 3.10+.
- **Verified Operator Boundaries**: Gate all write and network mutating commands with user review.
- **Audit Note**: No LICENSE file exists at the pinned commit; license is NOASSERTION (all rights reserved until clarified).

## Boundaries & Cross-Routing

- Gate full build export commands and remote asset publishing with user confirmation.
- Respect credential isolation: keep API keys in environment variables or vaults.
