# Karpathy 4 Principles — Reference Distillation

Concise, original reference summarizing four coding-agent principles derived from Andrej Karpathy's observations on LLM coding pitfalls, absorbed into `ponytail` rather than packaged as a separate catalog skill.

## Provenance & License Boundary

- **Upstream Repository**: <https://github.com/multica-ai/andrej-karpathy-skills> (canonical redirect of <https://github.com/forrestchang/andrej-karpathy-skills>)
- **Pinned Commit**: `2c606141936f1eeef17fa3043a72095b4765b9c2`
- **Verified SPDX License**: `NOASSERTION` — at commit `2c606141936f1eeef17fa3043a72095b4765b9c2`, GitHub reports `license: null` because there is no root `LICENSE` file in the repository, even though `.claude-plugin/plugin.json` and `skills/karpathy-guidelines/SKILL.md` declare `MIT` in metadata.
- **Redistribution Note**: Because no root license grant file is present, this note is written strictly in original words with zero verbatim copying of upstream prose or examples.
- **Catalog Placement**: Stored under `ponytail/references/` instead of creating a duplicate top-level skill because its scope-first and anti-bloat discipline directly overlaps `ponytail`.

## The Four Principles (Original Summary)

1. **Think Before Coding**
   State your assumptions up front before editing. When requirements allow more than one reasonable interpretation, lay out the options instead of choosing silently. Point out simpler approaches early, and pause to ask whenever ambiguity or conflicting evidence blocks a safe edit.
2. **Simplicity First**
   Deliver the smallest implementation that satisfies the actual request. Skip unrequested features, one-off wrapper abstractions, speculative configurability, and defensive branches for states that cannot occur. If a draft grows needlessly elaborate, pare it back to its direct core.
3. **Surgical Changes**
   Ensure every modified line traces directly to the task at hand. Follow surrounding conventions without drive-by formatting changes or unrelated refactors. Remove imports, variables, or helpers orphaned by your own edit, and report pre-existing dead code instead of deleting it unasked.
4. **Goal-Driven Execution**
   Translate broad requests into checkable completion criteria before writing code—such as reproducing a defect with a test before fixing it, checking rejected inputs for validation work, or confirming before/after parity for a refactor. For multi-step work, track an explicit `step -> verify` checklist until each check passes.

## Precedence & Conflict-Resolution Rules

Apply instructions in this strict order from highest to lowest authority:

1. **User request, repository `AGENTS.md`, and safety/security policies**
2. **Active lifecycle orchestrator (`superpowers` or `agentic-skills`)** for workflow, commit, review, and test cadence
3. **`ponytail` invariants** (Rule 4 never-cut list and Rule 3 scope completeness)
4. **Karpathy 4 principles** as default edit-level discipline inside each task

### Integration Notes

- **With `ponytail`**: Principle 2 (skipping impossible-state guards) never overrides `ponytail` Rule 4's never-cut items: trust-boundary validation, data-loss prevention, security, accessibility, hardware calibration, and explicit user requirements. Principle 3 (surgical edits) bars unrelated drive-by tweaks, never the broken callers, tests, or fixtures required by `ponytail` Rule 3. Clarification depth follows the active `ponytail` level (`lite`: implement and note the smaller option in one line; `full`: surface material ambiguity first; `ultra`: challenge unjustified scope before coding).
- **With `superpowers`**: When `superpowers` drives the session, it owns stage gates (`brainstorming` approval, `using-git-worktrees`, `writing-plans`, failing-test-first Red-Green-Refactor TDD, two-stage review, and fresh `verification-before-completion`). Apply these four principles inside each micro-task without bypassing any `superpowers` gate.
- **With `agentic-skills`**: When `agentic-skills` governs delivery (`/spec`, `/plan`, `/build`, `/test`, `/review`, `/ship`), it owns spec-first contracts, trunk-based atomic commits, OWASP/security/performance checks, and staged rollout verification. These four principles sharpen thin vertical slices and focused diffs during `/build` and `/code-simplify` without waiving required gates.

### Conflict Tie-Breaker Table

| Topic | Winning Rule | How to Resolve |
|---|---|---|
| **Test cadence** | Active orchestrator (`superpowers` / `agentic-skills`) | Keep strict TDD / spec-gated suites when an orchestrator is active; otherwise add one targeted check for non-trivial logic per `ponytail` Rule 5. |
| **Commit & branch cadence** | Active orchestrator / repo `AGENTS.md` | Follow worktree/atomic-commit rules when active; do not skip required commits or merge checks in the name of minimalism. |
| **Validation & security guards** | `ponytail` Rule 4 + repo policy | Never drop trust-boundary validation, data-loss handling, security, or accessibility checks as "speculative" under Principle 2. |
| **Unrelated cleanup & dead code** | Principle 3 (Surgical Changes) | Clean only orphans introduced by your diff; flag pre-existing dead code or adjacent cleanup opportunities for a separate task. |
