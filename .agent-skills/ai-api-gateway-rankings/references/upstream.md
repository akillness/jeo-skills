# Upstream Provenance: `lmdk321321/AI-API-Gateway-Rankings`

- **Repository**: <https://github.com/lmdk321321/AI-API-Gateway-Rankings>
- **Pinned Commit**: `717b8ac07755a51dad290ba0da94e99db5f73aa2` (`2026-12-13`)
- **License**: `NOASSERTION`
- **Primary Interface**: `workflow`

## Installation & Setup Channels

- Repository: `git clone https://github.com/lmdk321321/AI-API-Gateway-Rankings.git`
- Methodology & ranking artifacts: `METHODOLOGY.md`, `README.md`, `data/`, `index.html`
- No SPDX license file (`NOASSERTION`); inspect only as unvendored reference

## Key Architecture & Concepts

- **84 Relays / 6 Value Tiers**: Compares international AI API gateways and relays by USD per 1M token pricing and overall value score.
- **Transparent Scoring Docs**: Documents tier criteria and contribution workflow in `METHODOLOGY.md` and `CONTRIBUTING.md`.
- **Third-Party Relay Caution**: Third-party proxies see request/response payloads; keep sensitive enterprise traffic off unvetted relays.
- **Boundaries**: Route free official tiers to `awesome-free-ai-apis`, self-hosted gateways to `amrouter` / `freellm-router`, and local inference to `strata` / `all-uncensored-ai`.
