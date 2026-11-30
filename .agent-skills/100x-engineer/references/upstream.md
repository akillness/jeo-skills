# Upstream Provenance: `DeadInternetStudios/100x-engineer-skill`

- **Repository**: <https://github.com/DeadInternetStudios/100x-engineer-skill>
- **Pinned Commit**: `b3e610e494efe59ba4a1c1391d8e7e6d8094d38c` (`2026-11-30`)
- **License**: `MIT`
- **Primary Interface**: `workflow`

## Installation & Setup Channels

- Official repository: `git clone https://github.com/DeadInternetStudios/100x-engineer-skill`
- Check out pinned revision: `git checkout b3e610e494efe59ba4a1c1391d8e7e6d8094d38c`
- Required tools: node, npm

## Key Architecture & Concepts

- **Core Capability**: Operate DeadInternetStudios/100x-engineer-skill (100x), a coding-agent skill that turns prompts into formally verified, production-ready code by stating state, transitions, preconditions, postconditions, invariants and liveness for small blocks, checking every reachable state, and keeping a stale-aware verification ledger in the repo. Use when a substantial task deserves a plan, exhaustive small-block checks, multi-round review and a shipped PR. Do not use for one-line fixes, simple questions, or guaranteed productivity metrics; route small edits to debugging or code-refactoring and formal methods research to testing. Triggers on: 100x, 100x engineer, formally verified code, verification ledger, 100x-setup, 100x-overnight, DeadInternetStudios.
- **Environment Prerequisites**: Node.js 22+ with Claude Code, Cursor, Codex or Pi. Preflight runs offline in Python 3.10+.
- **Verified Operator Boundaries**: Gate all write and network mutating commands with user review.
- **Audit Note**: Upstream is a beta (`0.1.3`) skill requiring Node 22+ and a supported coding-agent host. Its own productivity claims are marketing, not verified outcomes; run `100x verify` and read the committed `verify/ledger.tsv` rather than trusting the headline. Installing this catalog skill copies operator docs only and never runs the upstream installer or downloads a pinned release.

## Boundaries & Cross-Routing

- Gate full build export commands and remote asset publishing with user confirmation.
- Respect credential isolation: keep API keys in environment variables or vaults.
