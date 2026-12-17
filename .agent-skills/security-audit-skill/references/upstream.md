# Upstream Provenance: `cloudflare/security-audit-skill`

- **Repository**: <https://github.com/cloudflare/security-audit-skill>
- **Pinned Commit**: `0f8d276b99c3d6ad50bd37c919d8ee76f92c5ba9` (`2026-12-17`)
- **License**: `MIT`
- **Primary Interface**: `workflow`

## Installation & Setup Channels

- Repository: `git clone https://github.com/cloudflare/security-audit-skill.git ~/src/security-audit-skill`
- Harness skill copy (dereferenced): `cp -rL ~/src/security-audit-skill/skills/security-audit <harness-skills-dir>/security-audit`
- Container isolation kit: `containers/README.md` & `containers/Dockerfile` (Docker / Podman / Cloudflare Containers); requires Node.js 18+ and git

## Key Architecture & Concepts

- **Multi-Phase Independent Verification**: Whole-codebase audit, branch-vs-main CI review, threat modeling, and a 6-phase isolated-agent workflow that pairs each finding (attack path, impact, fix) with an independent second-check verdict.
- **Prompt-Injection & Untrusted-Code Isolation**: Starts the agent outside the target repo and mounts untrusted repos read-only inside disposable containers with egress restricted to the LLM provider.
- **Cost & Verification Discipline**: Discloses time/cost upfront, treats default no-execution findings as leads rather than proof, and supports dual-run merging for higher recall.
- **Boundaries**: Authorized code audits only; route authorized external bug-bounty workflows to `claude-bughunter` and SIEM/Sigma/YARA detections to `agentic-attack-detections`.
