---
description: jeo-skills per-prompt Jev + subagent, work-brench/main branch, and backup/<version> push workflow rules
alwaysApply: true
---

# jeo-skills Branch, Jev & Subagent Workflow (`jeo-branch-workflow`)

이 규칙은 `jeo-skills` 저장소에서 모든 AI 에이전트와 작업자가 **매 프롬프트 Jev + subagent**, **`work-brench`/`main` 브랜치 운영**, **`backup/<버전명>` 푸시 백업**을 일관되게 지키도록 강제한다.

## 1. Per-Prompt Jev + Subagent (`매 프롬프트 jev + subagent 이용`)

- **Jev on every prompt**:
  - Run `node ~/.agents/jev/jev-harness.mjs --profile "${JEV_PROFILE:-agy}" <status|route-skills|review>` (using live local gateway `http://127.0.0.1:8017` with configured fallback; when invoking manually alongside `jeo-workflows.md`, run after `rtk` and `semble` if enabled).
  - Follow PreInvocation / UserPromptSubmit Jev hook `route-skills` output, or invoke `route-skills --top-k 2` when routing manually.
  - Run `review` before risky, structural, merge, or push actions, and record the Receipt v2 SHA-256 honestly (including the actual backend kind, model, tier, and verdict that ran).
  - Never claim `local` or `validated` execution succeeded if a fallback ran, the backend was `unvalidated`, or a check was skipped.
- **Subagents (`invoke_subagent`)**:
  - Delegate scoped research, parallel implementation with disjoint file ownership, or independent verification to subagents on every prompt where appropriate.
  - Keep edits minimal and verify subagent outputs before integrating.

## 2. Branch Policy (`main` & `work-brench`)

- **`main`**:
  - Always maintain `main` as the **most up-to-date verified integrated branch**, synced with `origin/main`.
  - **NEVER** edit files directly on `main`.
  - **NEVER** force-push `main`, rewrite history, or bypass hooks.
- **`work-brench`**:
  - Exact branch name: **`work-brench`** (do not rename or substitute).
  - All active development, skills, scripts, rules, tests, and docs work MUST happen on `work-brench`.

## 3. Push / Merge / Backup Policy (`backup/<버전명>`)

When shipping changes from `work-brench` to `origin`:

1. **Mandatory verification gates on `work-brench`** (plus Jev pre-merge `review`):
   - `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/validate-catalog-projections.py --self-test-rule-f`
   - `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/test_link_targets.py -v`
   - `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest scripts/test_security_lint_skills.py -v`
   - `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/security-lint-skills.py`
   - `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/validate-catalog-projections.py --strict-links`
   - `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/repair-skill-frontmatter.py --check`
   - `PYTHONDONTWRITEBYTECODE=1 python3 -B flatten_skills.py --dry-run`
   - Targeted Node/Python regression suites for touched areas (`node --test jev/*.test.mjs`, `scripts/test_*.py`, `/bin/bash scripts/test-runtime-config-writers.sh`) and zero `__pycache__` under `.agent-skills/`.
2. **Sync `main` with `origin/main`** via fast-forward only (`git fetch origin main && git checkout main && git merge --ff-only origin/main`). Never force-push `main` and never skip verification hooks.
3. **Merge verified `work-brench` into `main`** (`git merge --no-ff work-brench -m "merge: work-brench -> main (backup/<버전명>)"`).
4. **Create a versioned backup branch `backup/<버전명>`** from the merged `main` commit (default version read from `.agent-skills/skills.json` `"version"`, e.g., `backup/v2.1.0`).
   - If `backup/<버전명>` already exists locally or on `origin`, use **`backup/<버전명>-<suffix>`** instead.
   - **NEVER** overwrite, force-push, or force-delete existing `backup/*` branches.
5. **Push `main` and `backup/<버전명>` to `origin`**:
   - `git push origin main backup/<버전명>`
6. **Return to `work-brench` and fast-forward sync it to `main`**:
   - `git checkout work-brench && git merge --ff-only main`

### Helper Script

Use `.agents/scripts/push-with-backup.sh` to execute steps 2–6 safely:

```bash
.agents/scripts/push-with-backup.sh [--version <버전명>] [--dry-run] [--allow-untracked]
```

- Run with `--dry-run` first to inspect the exact command plan without mutating git state.
- Pass `--version <버전명>-<suffix>` if the default `v<skills.json version>` backup branch already exists.
- Pass `--allow-untracked` only when pre-existing local untracked files (for example `.mex/events/operations.jsonl` or `assets/img/`) must remain untouched; tracked staged or unstaged changes are still strictly refused.

## 4. Recorded Jev Review Receipt

- Receipt v2 SHA-256: `80d00f57b8d731106da9de8c90c219c6bf4857426053d36af889dc32a6a90ac1`
- Backend / Model / Tier: `local` (`qev` / `qev-0.8b-text-Q8_0`, tier `local_calibrated`, 2,045 ms)
- Verdict: `proposal_only` (`addresses_task=no conf=0.84`, `evidence_supports=no conf=0.83`, `unrelated_changes=yes conf=0.72` — pre-merge command JSON carried no inline test log; independent subagent review and local verification suites passed separately)
