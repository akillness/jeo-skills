#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: .agents/scripts/push-with-backup.sh [--version <버전명>] [--dry-run] [--allow-untracked] [--help]

Merge verified `work-brench` into `main`, create `backup/<버전명>`, push both
to `origin`, and fast-forward sync `work-brench` back to `main`.

Options:
  --version <ver>     Backup version label (default: v<.agent-skills/skills.json version>).
                      Leading "backup/" is stripped to avoid backup/backup/...
                      Use <ver>-<suffix> if backup/<ver> already exists.
  --dry-run           Print the planned git commands without mutating git state.
  --allow-untracked   Allow untracked files to stay untouched during merge/push
                      (tracked staged or unstaged changes are still refused).
  --help, -h          Show this help message and exit.

Safety guarantees:
  - Requires branch `work-brench` and a clean tracked working tree in live mode.
  - Refuses to overwrite or delete existing `backup/*` branches.
  - Never force-pushes, skips hooks, stashes, or resets hard.
EOF
}

die() {
  printf 'ERROR: %s\n' "$1" >&2
  exit 1
}

VERSION=""
DRY_RUN=false
ALLOW_UNTRACKED=false

while [[ $# -gt 0 ]]; do
  case "$1" in
    --version)
      [[ $# -ge 2 && -n "$2" ]] || die "--version requires a non-empty value"
      VERSION="$2"
      shift 2
      ;;
    --version=*)
      VERSION="${1#--version=}"
      [[ -n "$VERSION" ]] || die "--version requires a non-empty value"
      shift
      ;;
    --dry-run)
      DRY_RUN=true
      shift
      ;;
    --allow-untracked)
      ALLOW_UNTRACKED=true
      shift
      ;;
    --help|-h)
      usage
      exit 0
      ;;
    *)
      die "Unknown option: $1 (try --help)"
      ;;
  esac
done

REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null)" || die "Must be run inside a git repository"
cd "$REPO_ROOT"

if [[ -z "$VERSION" ]]; then
  [[ -f ".agent-skills/skills.json" ]] || die ".agent-skills/skills.json not found; pass --version <ver>"
  CATALOG_VERSION="$(PYTHONDONTWRITEBYTECODE=1 python3 -B -c "import json; d=json.load(open('.agent-skills/skills.json', encoding='utf-8')); v=d.get('version') if isinstance(d, dict) else None; print(v.strip() if isinstance(v, str) else '')")" || die "Failed to read version from .agent-skills/skills.json"
  [[ -n "$CATALOG_VERSION" ]] || die ".agent-skills/skills.json has no valid version; pass --version <ver>"
  VERSION="v${CATALOG_VERSION#v}"
fi

# Strip any leading "backup/" prefix so backup/backup/... is never produced.
NORM_VERSION="$VERSION"
while [[ "$NORM_VERSION" == backup/* ]]; do
  NORM_VERSION="${NORM_VERSION#backup/}"
done

[[ -n "$NORM_VERSION" ]] || die "Invalid backup version: '$VERSION'"
if [[ "$NORM_VERSION" == -* ]]; then
  die "Backup version must not start with '-': '$VERSION'"
fi
if [[ "$NORM_VERSION" =~ [[:space:]] ]]; then
  die "Backup version must not contain whitespace: '$VERSION'"
fi

BACKUP_BRANCH="backup/${NORM_VERSION}"
if ! git check-ref-format --branch "$BACKUP_BRANCH" >/dev/null 2>&1; then
  die "Invalid backup branch name: '$BACKUP_BRANCH'"
fi

CURRENT_BRANCH="$(git symbolic-ref --quiet --short HEAD || true)"
TRACKED_DIRTY=false
if ! git diff --quiet || ! git diff --cached --quiet; then
  TRACKED_DIRTY=true
fi
UNTRACKED_FILES="$(git ls-files --others --exclude-standard)"

if [[ "$DRY_RUN" == "true" ]]; then
  if [[ "$CURRENT_BRANCH" != "work-brench" ]]; then
    printf 'WARN [dry-run]: current branch is %q (expected "work-brench"; live run will refuse).\n' "${CURRENT_BRANCH:-DETACHED}" >&2
  fi
  if [[ "$TRACKED_DIRTY" == "true" ]]; then
    printf 'WARN [dry-run]: tracked working tree is dirty (live run will refuse).\n' >&2
  elif [[ -n "$UNTRACKED_FILES" && "$ALLOW_UNTRACKED" != "true" ]]; then
    printf 'WARN [dry-run]: untracked files present (live run will refuse unless --allow-untracked is passed).\n' >&2
  elif [[ -n "$UNTRACKED_FILES" ]]; then
    printf 'WARN [dry-run]: keeping untracked files untouched (--allow-untracked).\n' >&2
  fi
else
  [[ "$CURRENT_BRANCH" == "work-brench" ]] || die "Must be on branch 'work-brench' (current: '${CURRENT_BRANCH:-DETACHED}')"
  [[ "$TRACKED_DIRTY" != "true" ]] || die "Tracked working tree must be clean before merging and pushing. Commit or resolve changes first."
  if [[ -n "$UNTRACKED_FILES" ]]; then
    if [[ "$ALLOW_UNTRACKED" == "true" ]]; then
      printf 'WARN: leaving untracked files untouched (--allow-untracked):\n%s\n' "$UNTRACKED_FILES" >&2
    else
      die "Working tree has untracked files. Commit, ignore, remove them, or pass --allow-untracked."
    fi
  fi
  git show-ref --verify --quiet refs/heads/main || die "Local branch 'main' does not exist"
fi

if git show-ref --verify --quiet "refs/heads/${BACKUP_BRANCH}"; then
  die "Backup branch '${BACKUP_BRANCH}' already exists locally. Pass --version ${NORM_VERSION}-<suffix> instead."
fi

if [[ "$DRY_RUN" == "true" ]]; then
  cat <<EOF
[dry-run] Planned sequence for ${BACKUP_BRANCH}:
  1. git ls-remote --exit-code --heads origin refs/heads/${BACKUP_BRANCH}  (must not exist)
  2. git fetch origin main
  3. git checkout main
  4. git merge --ff-only origin/main
  5. (check: if work-brench is already ancestor of main, checkout work-brench && merge --ff-only main)
     git merge --no-ff work-brench -m "merge: work-brench -> main (${BACKUP_BRANCH})"
  6. git branch ${BACKUP_BRANCH} main
  7. git push --atomic origin main ${BACKUP_BRANCH}
  8. git checkout work-brench
  9. git merge --ff-only main
EOF
  exit 0
fi

# Verify backup branch does not already exist on origin.
REMOTE_STATUS=0
git ls-remote --exit-code --heads origin "refs/heads/${BACKUP_BRANCH}" >/dev/null 2>&1 || REMOTE_STATUS=$?
case "$REMOTE_STATUS" in
  0)
    die "Backup branch '${BACKUP_BRANCH}' already exists on origin. Pass --version ${NORM_VERSION}-<suffix> instead."
    ;;
  2)
    ;;
  *)
    die "Failed to check whether '${BACKUP_BRANCH}' exists on origin (git ls-remote exit ${REMOTE_STATUS})."
    ;;
esac

trap 'printf "ERROR: push-with-backup interrupted on branch %s; inspect git status (and abort any merge if needed) before retrying.\n" "$(git symbolic-ref --quiet --short HEAD || echo DETACHED)" >&2' ERR

git fetch origin main
git checkout main
git merge --ff-only origin/main

if git merge-base --is-ancestor work-brench main; then
  printf "INFO: 'work-brench' has no new commits to merge into 'main'; syncing 'work-brench' to 'main'.\n"
  git checkout work-brench
  git merge --ff-only main
  trap - ERR
  exit 0
fi

git merge --no-ff work-brench -m "merge: work-brench -> main (${BACKUP_BRANCH})"
git branch "$BACKUP_BRANCH" main
git push --atomic origin main "$BACKUP_BRANCH"
git checkout work-brench
git merge --ff-only main
trap - ERR

printf "OK: merged work-brench -> main, created and pushed %s, synced work-brench.\n" "$BACKUP_BRANCH"
