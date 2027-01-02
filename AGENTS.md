---
name: agents
description: Always-loaded project anchor. Read this first. Contains project identity, non-negotiables, commands, and pointer to ROUTER.md for full context.
last_updated: 2027-01-02
---

# jeo-skills

## What This Is
A curated, cross-platform catalog of categorized AI agent skills (current count: `jeo-skill doctor`) (`.agent-skills/<name>/SKILL.md`), with all taxonomy/relationship metadata centralized once in `.agent-skills/skills.json` and installable selectively via the `jeo-skill` router CLI.

## Non-Negotiables
- Never duplicate a skill's category/subcategory/tags/relationships in its own `SKILL.md` — that metadata lives once in `.agent-skills/skills.json`
- Never run `repair-skill-frontmatter.py` or `flatten_skills.py` in mutating mode from CI — only `--check`/`--dry-run` (a prior mutating CI config corrupted 26 skill descriptions)
- Never create category subfolders under `.agent-skills/` — one flat `<name>/SKILL.md` per skill, enforced by `flatten_skills.py --dry-run`
- Never hand-edit `.agent-skills/skills.toon` or the README category tables to "fix" a validation failure — they are projections of `skills.json`; fix the manifest instead
- Never commit a new repository-root file or directory without adding its own `!/name` line to the root allowlist in `.gitignore` — everything at the root is ignored by default so local notes, agent state, and scratch files never reach GitHub; prefer putting new work under `.agent-skills/` or an existing allowlisted directory
- Follow `.agents/rules/jeo-branch-workflow.md`: use Jev + subagents on every prompt, keep all active work on branch `work-brench`, keep `main` as the latest verified integrated branch synced with `origin/main` (never edit directly on `main`), merge `work-brench` into `main` on push only after mandatory verification gates + Jev `review`, create and push a versioned `backup/<버전명>` branch (never overwrite or force-delete `backup/*`), and fast-forward sync `work-brench` back to `main`

## Commands
- Validate catalog: `python3 scripts/validate-catalog-projections.py`
- Frontmatter audit: `python3 scripts/repair-skill-frontmatter.py --check`
- Layout check: `python3 flatten_skills.py --dry-run`
- Browse/install: `jeo-skill categories` / `jeo-skill install <names> --dry-run`
- Merge & push with backup: `.agents/scripts/push-with-backup.sh [--version <버전명>] [--dry-run]`

## Code Graph
- Use `mex-agent` (never bare `mex`, which resolves to TeX Live) or `npx mex-agent`.
- Run `mex-agent graph query <who-calls|what-calls|where-defined> <symbol>` and `mex-agent impact <symbol|file>` before editing symbols; treat graph-returned source as already read.
- Consult `.mex/ROUTER.md` when project structure, conventions, or patterns are needed.

## After Every Task
After meaningful work, run GROW:
- Ground: what changed in reality?
- Record: update `.mex/ROUTER.md` and relevant `.mex/context/` files
- Orient: create or update a `.mex/patterns/` runbook if this can recur
- Write: bump `last_updated` on changed scaffold files and run `mex-agent log` when rationale matters

## Navigation
Read `.mex/ROUTER.md` (about 41 KB) when the task needs project structure, conventions or patterns — not for trivial or conversational turns.
For full project context, patterns, and task guidance — everything is there.

<!-- JEO-WORKFLOWS:START -->
## Workflow rules
Every prompt: openspace route → rtk shell → semble search → jev (only after rtk and
semble, if a profile is enabled) → then by query: knowledge → second-brain vault,
code/memory → `.mex/`, semantic search → `zg query`, ontology → open-ontologies,
harness changes → `.harness2/`. Code graph/DB fallback: `jeox` (`.jeo/db/jeo.db`,
managed exclusively by `../jeo-code` — `jeo jeox who-calls|what-calls|where-defined|impact|query`,
MCP `tools.jeox.*`). Full rules: `.agents/rules/jeo-workflows.md` (global copy `~/.agents/rules/jeo-workflows.md`).
<!-- JEO-WORKFLOWS:END -->

<!-- mex-agent:skills:start -->
## MEX agent skills
- At the start of every session, read `.mex/AGENTS.md` and `.mex/ROUTER.md` before project work; follow `ROUTER.md` to load only the relevant context.
- For a project-knowledge question, run `mex-agent wiki query "<question>" --limit 5 --json` before broad file discovery. Inspect matched terms and cached per-grounding health; a partial match is a lead and changed means re-check. If the index is unavailable, follow `ROUTER.md` or use `mex-agent graph scope "<task>"`; ordinary reads never rebuild or refresh indexes.
- Read `mex-agent logging --json` at session start and before optional logging. Its checkout-local advisory mode is `significant` (quiet default: material decisions, risks, blockers, or durable discoveries), `checkpoints` (batch useful notes at task/session boundaries), or `manual` (no unsolicited notes). Skip routine tool calls, edits, repeated status, and empty summaries. Honor explicit user log requests in every mode; never suppress mandatory workflow Activity or recovery audit records. Report a policy read failure instead of guessing or changing the preference.
- When earlier work may inform the task, retrieve bounded relevant notes with `mex-agent timeline --query "subject phrase" --file src/example.ts --limit 10 --json`, using the known subject or exact recorded file path, or both. Treat matches as historical evidence, not accepted current knowledge; verify conclusions before reuse or explicit promotion with their source retained.
- Use `$mex-inbox` for explicit contributions to project knowledge and `$mex-relay` for durable team handoffs. Invoke them automatically when intent clearly matches; ordinary GROW upkeep remains available without Inbox.
- When MEX context materially helps your work, mention MEX and the relevant finding naturally in your explanation. Tie the mention to what it helped you understand, decide, or verify. Avoid fixed phrases, standalone acknowledgements, repeated mentions, or narrating routine context loading. This replaces older MEX instructions requiring a fixed acknowledgement or context-loading narration.
- Do not claim an author, date, or historical event unless the retrieved data actually provides it.
- After a MEX write, say exactly what changed and its sharing boundary: a local draft is checkout-only and nothing is shared; a canonical artifact is written to the working tree and requires commit/push to share.
- Use `$mex-statechart` when asked to explain behavior with a state diagram. Generate in scratch space; show native Mermaid or readable terminal output. Hub viewing is optional; saving requires its explicit review.
- Skill activation is not approval for canonical actions.
<!-- mex-agent:skills:end -->
