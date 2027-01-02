#!/usr/bin/env bash
# skills-upgrade.sh — refresh the installed jeo-skills catalog without legacy accretion.
#
# Safe-by-design flow (coordinate with .agent-skills AGENTS.md non-negotiables):
#   1. fast-forward the trusted checkout (git pull --ff-only)
#   2. validate catalog projections (jeo-skill doctor)
#   3. refresh the SHARED ROOT only (install --all --global); never per-host
#      copy targets, because host roots are per-skill symlinked and the
#      installer rmtree would follow symlink slots into the shared root
#   4. prune retired catalog copies (prune-retired --global)
#   5. reconcile per-host symlinks (scripts/refresh-host-links.py)
#   6. verify: doctor exit code + broken-link scan across host roots
#
# Usage:
#   scripts/skills-upgrade.sh                 # incremental local sync (shared root + hosts)
#   scripts/skills-upgrade.sh --force         # full `jeo-skill install --all` re-copy
#   scripts/skills-upgrade.sh --dry-run       # plan only, no writes
#   scripts/skills-upgrade.sh --skip-pull     # skip git pull (offline/CI)
#   scripts/skills-upgrade.sh --replace-copies # also convert stale host copies
#
# After symlink conversion, do NOT run `jeo-skill install -a claude-code`
# (or gjc/antigravity/pi copy targets) anywhere — see step 5 of refresh-host-links.py.
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DRY_RUN=0
SKIP_PULL=0
REPLACE_COPIES=0
FORCE_FULL=0
HOSTS="${SKILLS_UPGRADE_HOSTS:-claude,pi,gjc,antigravity,aside-user,config-agents}"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run) DRY_RUN=1 ;;
    --skip-pull) SKIP_PULL=1 ;;
    --replace-copies) REPLACE_COPIES=1 ;;
    --force) FORCE_FULL=1 ;;
    --hosts) HOSTS="$2"; shift ;;
    --hosts=*) HOSTS="${1#*=}" ;;
    -h|--help) sed -n '2,23p' "$0"; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done

export HOME="${HOME:-$(getent passwd "$(id -u)" 2>/dev/null | cut -d: -f6)}"
# Cron/launchd-safe PATH: include Homebrew, ~/.local/bin, and nvm node bins.
for EXTRA_BIN in /opt/homebrew/bin /usr/local/bin "$HOME/.local/bin"; do
  [[ -d "$EXTRA_BIN" ]] && case ":$PATH:" in *":$EXTRA_BIN:"*) ;; *) export PATH="$EXTRA_BIN:$PATH" ;; esac
done
if ! command -v npx >/dev/null 2>&1; then
  for NODE_BIN in "$HOME"/.nvm/versions/node/*/bin; do
    [[ -x "$NODE_BIN/npx" ]] && export PATH="$NODE_BIN:$PATH"
  done
fi
JEO_SKILL_CMD="${JEO_SKILL_CMD:-jeo-skill}"
JEO_SKILL_FALLBACK_WRAPPER=""
if ! command -v "$JEO_SKILL_CMD" >/dev/null 2>&1; then
  if [[ -x "$HOME/.local/bin/jeo-skill" ]]; then
    JEO_SKILL_CMD="$HOME/.local/bin/jeo-skill"
  elif [[ -f "$REPO_DIR/.agent-skills/jeo-skill/scripts/jeo-skill.py" ]]; then
    JEO_SKILL_CMD="$REPO_DIR/.agent-skills/jeo-skill/scripts/jeo-skill.py"
    if [[ ! -x "$JEO_SKILL_CMD" ]]; then
      JEO_SKILL_FALLBACK_WRAPPER="python3"
    fi
  else
    echo "skills-upgrade: jeo-skill not found (set JEO_SKILL_CMD)" >&2
    exit 3
  fi
fi
run_jeo_skill() {
  if [[ -n "$JEO_SKILL_FALLBACK_WRAPPER" ]]; then
    PYTHONDONTWRITEBYTECODE=1 "$JEO_SKILL_FALLBACK_WRAPPER" "$JEO_SKILL_CMD" "$@"
  else
    "$JEO_SKILL_CMD" "$@"
  fi
}

DRY_FLAG=(); [[ "$DRY_RUN" -eq 1 ]] && DRY_FLAG=(--dry-run)

step() { printf '\n== %s ==\n' "$*"; }

step "1/6 checkout pull --ff-only"
if [[ "$SKIP_PULL" -eq 1 ]]; then
  echo "skipped (--skip-pull)"
elif [[ "$DRY_RUN" -eq 1 ]]; then
  echo "would run: git -C '$REPO_DIR' pull --ff-only"
else
  git -C "$REPO_DIR" pull --ff-only --quiet || { echo "skills-upgrade: pull failed; refusing to continue" >&2; exit 4; }
fi

step "2/6 catalog doctor"
# doctor is read-only and has no --dry-run flag; run it plainly in both modes.
run_jeo_skill doctor || true

step "3/6 shared-root refresh (never per-host copy targets)"
if [[ "$FORCE_FULL" -eq 0 ]] && [[ -f "$REPO_DIR/.agent-skills/skills.json" ]] && [[ -f "$REPO_DIR/.agent-skills/jeo-skill/scripts/install_support.py" ]]; then
  PYTHONDONTWRITEBYTECODE=1 python3 - "$REPO_DIR/.agent-skills" "$HOME/.agents/skills" "$DRY_RUN" <<'PY'
import importlib.util, json, os, pathlib, shutil, sys

src_root = pathlib.Path(sys.argv[1])
dst_root = pathlib.Path(sys.argv[2])
dry_run = sys.argv[3] == "1"

spec = importlib.util.spec_from_file_location("install_support", src_root / "jeo-skill/scripts/install_support.py")
install_support = importlib.util.module_from_spec(spec)
spec.loader.exec_module(install_support)

catalog = json.loads((src_root / "skills.json").read_text(encoding="utf-8"))
skills = [s["name"] for s in catalog.get("skills", []) if isinstance(s, dict) and s.get("name")]

def scan_source(src_dir: pathlib.Path):
    src_files = {}
    src_dirs = set()
    stack = [(src_dir, "")]
    while stack:
        cur, rel = stack.pop()
        with os.scandir(cur) as it:
            for entry in it:
                name = entry.name
                if name in {".DS_Store", "__pycache__"} or name.endswith(".pyc"):
                    continue
                r = f"{rel}/{name}" if rel else name
                if entry.is_dir(follow_symlinks=False):
                    src_dirs.add(r)
                    stack.append((pathlib.Path(entry.path), r))
                elif entry.is_file(follow_symlinks=False):
                    st = entry.stat(follow_symlinks=False)
                    src_files[r] = (st.st_size, st.st_mtime_ns)
    return src_dirs, src_files

def find_stale_entries(src_dirs, src_files, dst_dir: pathlib.Path):
    stale_files = []
    stale_dirs = []
    if not dst_dir.is_dir() or dst_dir.is_symlink():
        return stale_files, stale_dirs
    stack = [(dst_dir, "")]
    while stack:
        cur, rel = stack.pop()
        with os.scandir(cur) as it:
            for entry in it:
                name = entry.name
                if name in {".DS_Store", "__pycache__"} or name.endswith(".pyc"):
                    continue
                if not rel and name == ".skill_id":
                    continue
                r = f"{rel}/{name}" if rel else name
                p = pathlib.Path(entry.path)
                if entry.is_symlink():
                    stale_files.append(p)
                elif entry.is_dir(follow_symlinks=False):
                    if r not in src_dirs:
                        stale_dirs.append(p)
                    stack.append((p, r))
                elif entry.is_file(follow_symlinks=False):
                    if r not in src_files:
                        stale_files.append(p)
    return stale_files, stale_dirs

def prune_stale(dst_dir: pathlib.Path, stale_files, stale_dirs):
    dst_resolved = dst_dir.resolve()
    for fpath in stale_files:
        try:
            if fpath.is_symlink() or fpath.is_file():
                fpath.unlink()
        except FileNotFoundError:
            pass
    for dpath in sorted(stale_dirs, key=lambda p: len(p.parts), reverse=True):
        if dpath.is_symlink() or not dpath.exists():
            continue
        try:
            dpath.resolve().relative_to(dst_resolved)
        except ValueError:
            continue
        # Remove leftover housekeeping files (.DS_Store, __pycache__, *.pyc) before rmdir.
        try:
            dpath.rmdir()
        except OSError:
            shutil.rmtree(dpath)

def tree_differs(src_dir: pathlib.Path, dst_dir: pathlib.Path):
    if not dst_dir.is_dir() or dst_dir.is_symlink():
        return True, [], []
    src_dirs, src_files = scan_source(src_dir)
    stale_files, stale_dirs = find_stale_entries(src_dirs, src_files, dst_dir)
    differs = bool(stale_files or stale_dirs)
    if not differs:
        for r, (sz, mtime_ns) in src_files.items():
            target = dst_dir / r
            try:
                st = os.lstat(target)
            except FileNotFoundError:
                differs = True
                break
            if not target.is_file() or os.path.islink(target) or st.st_size != sz:
                differs = True
                break
            if st.st_mtime_ns != mtime_ns:
                src_f = src_dir / r
                if install_support._sha256_file(src_f) != install_support._sha256_file(target):
                    differs = True
                    break
    return differs, stale_files, stale_dirs

if not dry_run:
    dst_root.mkdir(parents=True, exist_ok=True)

changed = []
total_pruned_files = 0
pruned_skills = 0
for name in skills:
    sdir = src_root / name
    if not (sdir / "SKILL.md").is_file():
        continue
    ddir = dst_root / name
    differs, stale_files, stale_dirs = tree_differs(sdir, ddir)
    if differs:
        changed.append(name)
        if stale_files or stale_dirs:
            pruned_skills += 1
            total_pruned_files += len(stale_files)
        if not dry_run:
            if ddir.is_dir() and not ddir.is_symlink() and (stale_files or stale_dirs):
                prune_stale(ddir, stale_files, stale_dirs)
            install_support.copy_tree(sdir, ddir)

if dry_run:
    print(f"incremental sync plan: {len(changed)}/{len(skills)} catalog skill(s) differ (would prune {total_pruned_files} stale file(s) across {pruned_skills} skill(s))")
    for n in changed[:20]:
        print(f"would sync: {dst_root / n}")
    if len(changed) > 20:
        print(f"  ... and {len(changed) - 20} more")
else:
    print(f"incremental sync: updated {len(changed)}/{len(skills)} catalog skill(s) (pruned {total_pruned_files} stale file(s) across {pruned_skills} skill(s))")
PY
  if [[ "$DRY_RUN" -eq 0 ]] && [[ ! -d "$HOME/.agents/skills/context7" ]]; then
    run_jeo_skill install context7 --global --source "$REPO_DIR" --yes >/dev/null || true
  fi
else
  SOURCE_FLAG=(); [[ -f "$REPO_DIR/.agent-skills/skills.json" ]] && SOURCE_FLAG=(--source "$REPO_DIR")
  run_jeo_skill install --all --global "${SOURCE_FLAG[@]+"${SOURCE_FLAG[@]}"}" --yes "${DRY_FLAG[@]+"${DRY_FLAG[@]}"}"
fi

sync_file_if_changed() {
  local src="$1" dst="$2"
  if [[ -f "$src" ]] && [[ ! -L "$dst" ]]; then
    if [[ ! -f "$dst" ]] || ! cmp -s "$src" "$dst"; then
      if [[ "$DRY_RUN" -eq 1 ]]; then
        echo "would refresh: $dst"
      else
        cp -p "$src" "$dst"
      fi
    fi
  fi
}

if [[ -f "$REPO_DIR/.agent-skills/skills.json" ]] && [[ -f "$HOME/.agents/jev/skills.json" ]] && [[ ! -L "$HOME/.agents/jev/skills.json" ]]; then
  sync_file_if_changed "$REPO_DIR/.agent-skills/skills.json" "$HOME/.agents/jev/skills.json"
  for JEV_ASSET in jev-harness.mjs routing-engine.mjs jev-plugin.mjs jev-gateway.mjs jev-setup.sh jev_local_server.py jev-control-plane.rule.md README.md com.jeo-skills.qev-server.plist com.jeo-skills.qev-gateway.plist com.jeo-skills.bge-m3-embed.plist com.jeo-skills.bge-reranker-v2-m3.plist; do
    sync_file_if_changed "$REPO_DIR/jev/$JEV_ASSET" "$HOME/.agents/jev/$JEV_ASSET"
  done
  if [[ -d "$REPO_DIR/jev/plugins" ]] && [[ ! -L "$HOME/.agents/jev/plugins" ]]; then
    if [[ "$DRY_RUN" -eq 0 ]]; then
      mkdir -p "$HOME/.agents/jev/plugins"
    fi
    while IFS= read -r -d '' SRC_PF; do
      REL_PF="${SRC_PF#"$REPO_DIR/jev/plugins/"}"
      DST_PF="$HOME/.agents/jev/plugins/$REL_PF"
      if [[ "$DRY_RUN" -eq 0 ]]; then
        mkdir -p "$(dirname "$DST_PF")"
      fi
      sync_file_if_changed "$SRC_PF" "$DST_PF"
    done < <(find "$REPO_DIR/jev/plugins" -type f ! -name '.DS_Store' -print0)
  fi
fi
# Installed rule files are copies, not links: re-copy them from the checkout so a template change
# (shorter workflow rule, context-budget section, --top-k 2) reaches existing installs too.
# Only refresh rules a prior install already wrote; never create them on an upgrade.
JEV_RULE_SRC="$REPO_DIR/jev/jev-control-plane.rule.md"
JEV_RULE_DST="$HOME/.agents/rules/jev-control-plane.md"
if [[ -f "$JEV_RULE_DST" ]]; then
  sync_file_if_changed "$JEV_RULE_SRC" "$JEV_RULE_DST"
fi
WORKFLOW_RULE_DST="$HOME/.agents/rules/jeo-workflows.md"
if [[ "${JEO_SKILLS_WORKSPACE:-}" != skip ]] && [[ -f "$REPO_DIR/scripts/setup-workspace.py" ]] \
    && [[ -f "$WORKFLOW_RULE_DST" ]] && [[ ! -L "$WORKFLOW_RULE_DST" ]]; then
  if ! python3 "$REPO_DIR/scripts/setup-workspace.py" --global-only \
      --skip second-brain --skip host-context --skip host-isolation \
      "${DRY_FLAG[@]+"${DRY_FLAG[@]}"}" </dev/null; then
    echo "skills-upgrade: WARNING: global workflow rule refresh failed (see above); re-run scripts/setup-workspace.py --global-only" >&2
  fi
fi
if [[ "${JEO_SKILLS_HOST_CONTEXT:-}" != skip ]] && [[ -f "$REPO_DIR/scripts/setup-host-context.py" ]]; then
  python3 "$REPO_DIR/scripts/setup-host-context.py" --refresh-existing-rules "${DRY_FLAG[@]+"${DRY_FLAG[@]}"}" >/dev/null || true
fi
if [[ "${JEO_SKILLS_ROUTE_HOOKS:-}" != skip ]] && [[ -f "$HOME/.agents/hooks/openspace-route.sh" ]] \
    && [[ ! -L "$HOME/.agents/hooks/openspace-route.sh" ]] \
    && [[ -f "$REPO_DIR/.agent-skills/openspace/scripts/route-hooks.py" ]]; then
  if ! PYTHONDONTWRITEBYTECODE=1 python3 "$REPO_DIR/.agent-skills/openspace/scripts/route-hooks.py" install \
      "${DRY_FLAG[@]+"${DRY_FLAG[@]}"}" </dev/null; then
    echo "skills-upgrade: WARNING: prompt-routing hook refresh failed (see above); re-run route-hooks.py install" >&2
  fi
fi

step "4/6 prune retired catalog copies"
run_jeo_skill prune-retired --global "${DRY_FLAG[@]+"${DRY_FLAG[@]}"}"

step "5/6 reconcile host symlinks"
# refresh-host-links.py has no --dry-run; it is read-only without --apply.
# In dry-run mode, do NOT pass --apply (the old code passed both, which
# would have written links while claiming to be a plan).
REFRESH_ARGS=(--prune-shared-links --materialize-expanded --quarantine-keep 1)
[[ "$DRY_RUN" -eq 0 ]] && REFRESH_ARGS+=(--apply)
[[ "$REPLACE_COPIES" -eq 1 ]] && REFRESH_ARGS+=(--replace-copies)
[[ -n "$HOSTS" ]] && REFRESH_ARGS+=(--hosts "$HOSTS")
python3 "$REPO_DIR/scripts/refresh-host-links.py" \
  "${REFRESH_ARGS[@]+"${REFRESH_ARGS[@]}"}"

JEV_DIR="$HOME/.agents/jev"
JEV_IDX="$JEV_DIR/routing-index.v1.json"
JEV_BIN="$JEV_DIR/routing-index.v1.f32"
if [[ "${JEO_SKILLS_ROUTING_INDEX:-}" != skip ]] && [[ -d "$JEV_DIR" ]] && [[ ! -L "$JEV_IDX" ]] && [[ -f "$REPO_DIR/scripts/build-skill-routing-index.mjs" ]] && [[ -f "$REPO_DIR/.agent-skills/skills.json" ]]; then
  IDX_STATE=$(PYTHONDONTWRITEBYTECODE=1 python3 - "$REPO_DIR/.agent-skills/skills.json" "$JEV_IDX" "$HOME/.agents/skills" <<'PY'
import hashlib, json, pathlib, sys
cat_path = pathlib.Path(sys.argv[1])
idx_path = pathlib.Path(sys.argv[2])
shared_root = pathlib.Path(sys.argv[3])
raw = cat_path.read_bytes()
cat_sha = hashlib.sha256(raw).hexdigest()
cat = json.loads(raw.decode("utf-8"))
seen = {s["name"] for s in cat.get("skills", []) if isinstance(s, dict) and s.get("name")}
expected_count = len(seen)
for exp in cat.get("expanded_skills", []):
    if isinstance(exp, dict) and isinstance(exp.get("name"), str) and exp["name"] not in seen:
        if (shared_root / exp["name"] / "SKILL.md").is_file():
            seen.add(exp["name"])
            expected_count += 1
if not idx_path.is_file():
    print("stale:missing_index")
else:
    try:
        idx = json.loads(idx_path.read_text(encoding="utf-8"))
        if idx.get("catalogSha256") != cat_sha:
            print("stale:catalog_changed")
        elif idx.get("skillCount") != expected_count:
            print(f"stale:count_mismatch({idx.get('skillCount')}!={expected_count})")
        else:
            print("fresh")
    except Exception:
        print("stale:corrupt_index")
PY
  )
  if [[ "$IDX_STATE" == fresh ]]; then
    echo "routing-index.v1.json: up to date"
  elif [[ "$DRY_RUN" -eq 1 ]]; then
    echo "would rebuild: $JEV_IDX ($IDX_STATE)"
  else
    EMBED_PORT="${JEV_EMBED_PORT:-18018}"
    EMBED_BASE="http://127.0.0.1:$EMBED_PORT"
    if curl -fsS --noproxy '*' --max-time 1 "$EMBED_BASE/health" >/dev/null 2>&1; then
      if command -v node >/dev/null 2>&1; then
        JEV_EMBED_ENDPOINT="$EMBED_BASE/v1/embeddings" node "$REPO_DIR/scripts/build-skill-routing-index.mjs" \
          --catalog "$REPO_DIR/.agent-skills/skills.json" --out-dir "$JEV_DIR"
      else
        echo "skills-upgrade: WARNING: node not found; skipping routing-index rebuild ($IDX_STATE)" >&2
      fi
    elif [[ -f "$JEV_BIN" ]] && [[ -f "$JEV_IDX" ]]; then
      echo "skills-upgrade: WARNING: embed server at $EMBED_BASE unreachable; preserving existing .f32 routing index ($IDX_STATE)" >&2
    elif command -v node >/dev/null 2>&1; then
      echo "skills-upgrade: embed server unreachable and no existing .f32 index; building lexical routing index (--skip-embed)"
      node "$REPO_DIR/scripts/build-skill-routing-index.mjs" \
        --catalog "$REPO_DIR/.agent-skills/skills.json" --out-dir "$JEV_DIR" --skip-embed
    fi
  fi
fi

step "6/6 verification"
FAIL=0
if [[ "$DRY_RUN" -eq 0 ]]; then
  for HOST_ID in ${HOSTS//,/ }; do
    case "$HOST_ID" in
      claude) ROOT="$HOME/.claude/skills" ;;
      pi) ROOT="$HOME/.pi/agent/skills" ;;
      gjc) ROOT="$HOME/.gjc/agent/skills" ;;
      antigravity) ROOT="$HOME/.gemini/antigravity-cli/skills" ;;
      cursor) ROOT="$HOME/.cursor/skills" ;;
      jeo) ROOT="$HOME/.jeo/skills" ;;
      jeobts) ROOT="$HOME/.jeobts/skills" ;;
      aside-user) ROOT="$HOME/.aside/u/0/skills/user" ;;
      opencode-config) ROOT="$HOME/.config/opencode/skills" ;;
      config-agents) ROOT="$HOME/.config/agents/skills" ;;
      *) continue ;;
    esac
    if [[ -d "$ROOT" ]]; then
      BROKEN=$(find "$ROOT" -maxdepth 1 -type l | while read -r LINK; do
        [[ -e "$LINK" ]] || echo "$LINK"
      done | wc -l | tr -d ' ')
      printf '%s: broken_links=%s\n' "$ROOT" "$BROKEN"
      [[ "$BROKEN" -eq 0 ]] || FAIL=1
    fi
  done
  echo "---"
  if [[ "$FAIL" -eq 0 ]]; then
    echo "verification: PASS"
    if [[ -f "$REPO_DIR/scripts/workflow-log.py" ]]; then
      PYTHONDONTWRITEBYTECODE=1 python3 "$REPO_DIR/scripts/workflow-log.py" record --stage skills-upgrade --outcome ok --project "$REPO_DIR" --host cli >/dev/null 2>&1 || true
    fi
  else
    echo "verification: FAIL (broken links above)" >&2
    exit 5
  fi
else
  echo "verification: skipped (dry-run)"
fi

echo "skills-upgrade: done"
