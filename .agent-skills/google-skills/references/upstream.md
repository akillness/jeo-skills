# Upstream Provenance: `google/skills`

- **Repository**: <https://github.com/google/skills>
- **Pinned Commit**: `b1bd1fc39225d75993056b6e973509bb7d8327d6` (`2026-12-17`)
- **License**: `Apache-2.0`
- **Primary Interface**: `workflow`

## Installation & Setup Channels

- Repository: `git clone https://github.com/google/skills.git`
- Selective CLI install/update: `npx skills add google/skills` / `npx skills update` (from skills.sh)
- Catalog index & plugins: `index.json`, `skills/`, `plugins/`, `.claude-plugin/`

## Key Architecture & Concepts

- **Official Google Skills Registry**: Central Apache-2.0 catalog following the Agent Skills standard for Google products and Google Cloud recipes/solutions.
- **Machine-Readable `index.json`**: Enables deterministic discovery of IAM, onboarding, foundation-builder, Agent Gateway security, and analytics skills without scraping.
- **Selective Adoption Discipline**: Install only task-relevant skills to avoid context bloat and keep GCP/IAM side effects user-gated.
- **Boundaries**: Route Anthropic official skills to `official-agent-skills` and Google Workspace productivity flows to `google-workspace`.
