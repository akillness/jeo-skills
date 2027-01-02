#!/usr/bin/env python3
"""Reconcile host skill roots with the shared root via per-skill symlinks.

Policy (matches the 2026-11 host symlink conversion):

- The shared install root is ``~/.agents/skills`` (respects
  ``JEO_SKILLS_SHARED_ROOT``). Every catalog skill installed there should be
  visible to enabled hosts through a per-skill symlink, never a copy.
- Host entry for a catalog skill:
    * missing            -> create symlink to the shared root
    * symlink (healthy)  -> leave untouched
    * symlink (dangling) -> remove (it points into the shared root or stale path)
    * real dir/file      -> host-local legacy copy; replace only when
                            ``--replace-copies`` is given (quarantined first)
- Non-catalog entries (anything whose name is not in the catalog) are always
  preserved. The shared root itself is never mutated by this script.
- A host root that is itself a symlink to the shared root is skipped with a
  warning (re-running copy-based installers on such a root is dangerous).

Usage:
  python3 refresh-host-links.py            # dry-run plan
  python3 refresh-host-links.py --apply    # reconcile for real
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True

_LIB_DIR = Path(__file__).resolve().parent / "lib"
if str(_LIB_DIR) not in sys.path:
    sys.path.insert(0, str(_LIB_DIR))

from hosts_registry import (  # noqa: E402
    PRUNE_DANGLING_HOSTS,
    SHARED_ROOT_ENV,
    SHARED_ROOT_HOSTS,
    all_link_hosts,
    all_supported_hosts,
    shared_root,
)

CATALOG_JSON_ENV = "JEO_SKILLS_CATALOG_JSON"
DEFAULT_HOSTS: dict[str, Path] = all_link_hosts()
SUPPORTED_HOSTS: dict[str, Path] = all_supported_hosts()


def _load_catalog_data() -> dict | list:
    here = Path(__file__).resolve().parent
    configured = os.environ.get(CATALOG_JSON_ENV)
    path = Path(configured).expanduser() if configured else here.parent / ".agent-skills" / "skills.json"
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def _extract_names(items: object) -> set[str]:
    if isinstance(items, dict):
        return set(items.keys())
    if not isinstance(items, list):
        return set()
    names: set[str] = set()
    for item in items:
        if isinstance(item, dict):
            names.add(item["name"])
        else:
            names.add(str(item))
    return names


def catalog_names() -> set[str]:
    data = _load_catalog_data()
    if isinstance(data, dict):
        names = _extract_names(data.get("skills", []))
        names |= _extract_names(data.get("expanded_skills", []))
        return names
    return _extract_names(data)


def expanded_entries() -> list[dict]:
    data = _load_catalog_data()
    if isinstance(data, dict) and isinstance(data.get("expanded_skills"), list):
        return [e for e in data["expanded_skills"] if isinstance(e, dict)]
    return []


def retired_names() -> set[str]:
    data = _load_catalog_data()
    if isinstance(data, dict) and isinstance(data.get("retired_skills"), dict):
        return {str(name) for name in data["retired_skills"].keys()}
    return set()


def _copy_expanded_dir(src_dir: Path, dst_dir: Path, shared: Path) -> None:
    """Copy a bundled expansion skill folder into `shared/<name>` without following symlinks."""
    if not src_dir.is_dir() or os.path.islink(src_dir):
        raise ValueError(f"Unsafe expansion source directory: {src_dir}")
    resolved_shared = shared.resolve()
    if not src_dir.resolve().is_relative_to(resolved_shared):
        raise ValueError(f"Expansion source escapes shared root: {src_dir}")
    stage_dir = Path(tempfile.mkdtemp(prefix=f".tmp-{dst_dir.name}-", dir=str(dst_dir.parent)))
    try:
        for cur, dirs, files in os.walk(src_dir, followlinks=False):
            cur_path = Path(cur)
            dirs[:] = [d for d in dirs if d != "__pycache__" and not os.path.islink(cur_path / d)]
            rel = cur_path.relative_to(src_dir)
            out_dir = stage_dir / rel
            out_dir.mkdir(parents=True, exist_ok=True)
            for fn in files:
                if fn == ".DS_Store" or fn.endswith(".pyc"):
                    continue
                src_file = cur_path / fn
                if os.path.islink(src_file):
                    continue
                shutil.copy2(src_file, out_dir / fn)
        os.replace(stage_dir, dst_dir)
    except Exception:
        shutil.rmtree(stage_dir, ignore_errors=True)
        raise


def plan_expanded(shared: Path, expanded: list[dict]) -> tuple[list[dict], dict[str, Path]]:
    """Plan materialization of bundled `expanded_skills` from installed parents (read-only)."""
    actions: list[dict] = []
    planned_slots: dict[str, Path] = {}
    resolved_shared = shared.resolve()
    for entry in expanded:
        name = entry.get("name")
        parent = entry.get("parent")
        source_path = entry.get("source_path")
        if not all(isinstance(v, str) and v for v in (name, parent, source_path)):
            continue
        dst = shared / name
        if dst.exists() or os.path.islink(dst):
            continue
        if not (shared / parent).is_dir():
            continue
        src_md = shared / source_path
        if not src_md.is_file() or os.path.islink(src_md) or not src_md.resolve().is_relative_to(resolved_shared):
            continue
        actions.append(_action("shared", name, "materialize-expanded", dst, detail=f"from={source_path}", extra={"source": str(src_md.parent)}))
        planned_slots[name] = dst
    return actions, planned_slots


def materialize_expanded(shared: Path, expanded: list[dict], *, apply: bool) -> list[dict]:
    """Ensure bundled `expanded_skills` from installed parents exist at `shared/<name>`."""
    actions, _ = plan_expanded(shared, expanded)
    if apply:
        for item in actions:
            _copy_expanded_dir(Path(item["source"]), Path(item["target"]), shared)
    return actions


def _resolve_link_target(root: Path, raw: Path) -> Path:
    joined = raw if raw.is_absolute() else (root / raw)
    return Path(os.path.normpath(str(joined)))


def is_inside_shared(candidate: Path, shared: Path) -> bool:
    norm_cand = Path(os.path.normpath(str(candidate.absolute())))
    norm_shared = Path(os.path.normpath(str(shared.absolute())))
    try:
        norm_cand.relative_to(norm_shared)
        return True
    except ValueError:
        pass
    try:
        real_parent = Path(os.path.realpath(norm_cand.parent))
        real_cand = real_parent / norm_cand.name
        real_shared = Path(os.path.realpath(norm_shared))
        real_cand.relative_to(real_shared)
        return True
    except ValueError:
        return False


def _host_is_symlinked_or_missing(root: Path, shared: Path) -> str | None:
    """Return a skip action name when the host root must not be touched."""
    if os.path.realpath(root) == os.path.realpath(shared):
        return "skip-symlinked-root"
    if os.path.islink(root):
        return "skip-symlinked-root"
    if not root.is_dir():
        return "skip-missing-root"
    return None


def plan_host(
    host: str,
    root: Path,
    shared: Path,
    catalog: set[str],
    replace_copies: bool,
    extra_slots: dict[str, Path] | None = None,
    retired: set[str] | None = None,
) -> list[dict]:
    """Compute reconciliation actions for one host root (read-only)."""
    skip = _host_is_symlinked_or_missing(root, shared)
    if skip:
        return [{"host": host, "name": "<root>", "action": skip, "detail": str(root)}]

    shared_slots = {n: (shared / n) for n in catalog if (shared / n).is_dir()}
    if extra_slots:
        for n, path in extra_slots.items():
            if n in catalog and n not in shared_slots:
                shared_slots[n] = path
    expected = [n for n in sorted(catalog) if n in shared_slots]

    entries: dict[str, Path] = {}
    for entry in sorted(root.iterdir()):
        if entry.name in catalog:
            entries[entry.name] = entry

    actions: list[dict] = []
    for name in expected:
        entry = entries.get(name)
        target = shared_slots[name]
        if entry is None:
            actions.append(_action(host, name, "create-link", target))
            continue
        if os.path.islink(entry):
            raw = Path(os.readlink(entry))
            resolved = _resolve_link_target(root, raw)
            if resolved.exists() and target.exists() and resolved.samefile(target):
                continue  # healthy link, nothing to do
            if not resolved.exists() or is_inside_shared(resolved, shared):
                actions.append(_action(host, name, "relink", target, detail=f"current={resolved}"))
            else:
                actions.append(_action(host, name, "keep-external-link", detail=f"current={resolved}"))
        else:
            # Real dir/file legacy copy for a catalog skill.
            choice = "replace-copy" if replace_copies else "keep-copy"
            actions.append(_action(host, name, choice, target, detail=str(entry)))

    # Catalog names missing from the shared root: their links are stale.
    for name, entry in entries.items():
        if name in shared_slots or not os.path.islink(entry):
            continue
        raw = Path(os.readlink(entry))
        resolved = _resolve_link_target(root, raw)
        if not resolved.exists() or is_inside_shared(resolved, shared):
            actions.append(_action(host, name, "remove-stale-link", detail=f"target={resolved}"))

    # Retired catalog skills: prune symlinks that dangle or point into the shared root.
    if retired:
        for entry in sorted(root.iterdir()):
            if entry.name not in retired or entry.name in entries or not os.path.islink(entry):
                continue
            raw = Path(os.readlink(entry))
            resolved = _resolve_link_target(root, raw)
            if not resolved.exists() or is_inside_shared(resolved, shared):
                actions.append(_action(host, entry.name, "remove-stale-link", detail=f"retired target={resolved}"))

    return actions



def plan_dangling_shared_links(host: str, root: Path, shared: Path) -> list[dict]:
    """Plan removal of dangling symlinks inside `root` that point into `shared`."""
    skip = _host_is_symlinked_or_missing(root, shared)
    if skip:
        return [{"host": host, "name": "<root>", "action": skip, "detail": str(root)}]
    actions: list[dict] = []
    for entry in sorted(root.iterdir()):
        if not os.path.islink(entry):
            continue
        raw = Path(os.readlink(entry))
        resolved = _resolve_link_target(root, raw)
        if not entry.exists() and is_inside_shared(resolved, shared):
            actions.append(_action(host, entry.name, "remove-stale-link", detail=f"target={resolved}"))
    return actions


def plan_shared_link_prune(shared: Path, roots: dict[str, Path] | None = None) -> list[dict]:
    """Plan removal of redundant symlinks in shared-root hosts that point into `shared`.

    Real directories, non-catalog external symlinks (e.g. ~/.orchestra/skills/*),
    and symlinked root directories themselves are always left untouched.
    """
    targets = roots if roots is not None else SHARED_ROOT_HOSTS
    actions: list[dict] = []
    for host, raw_root in targets.items():
        root = raw_root.expanduser()
        skip = _host_is_symlinked_or_missing(root, shared)
        if skip:
            continue
        for entry in sorted(root.iterdir()):
            if not os.path.islink(entry):
                continue
            raw = Path(os.readlink(entry))
            resolved = _resolve_link_target(root, raw)
            if is_inside_shared(resolved, shared):
                actions.append(_action(host, entry.name, "prune-shared-link", detail=f"target={resolved}"))
    return actions

def _state_dir() -> Path:
    configured = os.environ.get("JEO_SKILLS_STATE_DIR") or os.environ.get("JEO_SKILL_STATE_DIR")
    if configured:
        return Path(configured).expanduser()
    xdg = os.environ.get("XDG_STATE_HOME", "~/.local/state")
    return Path(xdg).expanduser() / "jeo-skill"


def _quarantine_base_dir() -> Path:
    return _state_dir() / "quarantine" / "links"


def _allocate_quarantine_root() -> Path:
    base = _quarantine_base_dir()
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    candidate = base / f"upgrade-{ts}"
    if candidate.exists():
        candidate = base / f"upgrade-{ts}-{os.getpid()}"
    suffix = 1
    while candidate.exists():
        candidate = base / f"upgrade-{ts}-{os.getpid()}-{suffix}"
        suffix += 1
    return candidate


def _quarantine_root() -> Path:
    return _allocate_quarantine_root()


def plan_quarantine_prune(
    keep_count: int | None = 1,
    max_age_days: float | None = None,
    *,
    quarantine_base: Path | None = None,
    now: float | None = None,
) -> list[dict]:
    """Plan retention pruning of stale backup subdirectories under the quarantine root."""
    base = _quarantine_base_dir() if quarantine_base is None else quarantine_base
    if not base.is_dir() or os.path.islink(base):
        return []
    keep_n = None if (keep_count is None or keep_count < 0) else int(keep_count)
    if keep_n is None and max_age_days is None:
        return []
    current_time = time.time() if now is None else float(now)
    cutoff = None if max_age_days is None else current_time - (max(0.0, float(max_age_days)) * 86400.0)

    dirs: list[tuple[float, str, Path]] = []
    for entry in base.iterdir():
        if os.path.islink(entry) or not entry.is_dir():
            continue
        try:
            mtime = entry.stat().st_mtime
        except OSError:
            mtime = 0.0
        dirs.append((mtime, entry.name, entry))
    dirs.sort(key=lambda item: (item[0], item[1]), reverse=True)

    actions: list[dict] = []
    for idx, (mtime, name, path) in enumerate(dirs):
        prune_for_count = keep_n is not None and idx >= keep_n
        prune_for_age = cutoff is not None and mtime < cutoff and (keep_n is None or idx >= keep_n)
        if prune_for_count or prune_for_age:
            reasons: list[str] = []
            if prune_for_count:
                reasons.append(f"beyond keep={keep_n}")
            if prune_for_age:
                reasons.append(f"older than {max_age_days}d")
            actions.append(
                _action(
                    "quarantine",
                    name,
                    "prune-quarantine",
                    target=path,
                    detail=", ".join(reasons),
                )
            )
    return actions


def _move_to_quarantine(entry: Path, host: str, name: str, quarantine_root: Path) -> Path:
    quarantined = quarantine_root / f"{host}__{name}"
    if quarantined.exists() or os.path.islink(quarantined):
        idx = 1
        while (quarantine_root / f"{host}__{name}__{idx}").exists():
            idx += 1
        quarantined = quarantine_root / f"{host}__{name}__{idx}"
    quarantined.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    try:
        os.chmod(quarantined.parent, 0o700)
    except OSError:
        pass
    shutil.move(str(entry), str(quarantined))
    return quarantined


def apply_action(
    item: dict,
    host_roots: dict[str, Path],
    shared: Path | None = None,
    quarantine_root: Path | None = None,
) -> str:
    action = item["action"]
    if action in ("skip-symlinked-root", "skip-missing-root", "keep-copy", "keep-external-link"):
        return "noop"
    if action == "materialize-expanded":
        if shared is None:
            raise ValueError("shared path is required to materialize-expanded")
        _copy_expanded_dir(Path(item["source"]), Path(item["target"]), shared)
        return "materialized"
    if action == "prune-quarantine":
        q_dir = Path(item["target"])
        if q_dir.is_dir() and not os.path.islink(q_dir):
            shutil.rmtree(q_dir)
            return "pruned-quarantine"
        return "noop"
    root = host_roots[item["host"]]
    entry = root / item["name"]
    if action in ("remove-stale-link", "prune-shared-link"):
        entry.unlink()
        return {"remove-stale-link": "removed-stale-link", "prune-shared-link": "pruned-shared-link"}[action]
    if action in ("create-link", "relink", "replace-copy"):
        q_root = quarantine_root if quarantine_root is not None else _allocate_quarantine_root()
        if action == "replace-copy":
            _move_to_quarantine(entry, item["host"], item["name"], q_root)
        elif entry.exists() or os.path.islink(entry):
            if os.path.islink(entry):
                entry.unlink()
            else:
                _move_to_quarantine(entry, item["host"], item["name"], q_root)
        os.symlink(item["target"], entry)
        return {"create-link": "created", "relink": "relinked", "replace-copy": "replaced"}[action]
    return "noop"


def _action(
    host: str,
    name: str,
    action: str,
    target: Path | None = None,
    detail: str | None = None,
    extra: dict | None = None,
) -> dict:
    item = {"host": host, "name": name, "action": action}
    if target is not None:
        item["target"] = str(target)
    if detail:
        item["detail"] = detail
    if extra:
        item.update(extra)
    return item


def main() -> int:
    link_hosts = all_link_hosts()
    supported_hosts = all_supported_hosts()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument(
        "--hosts",
        default=",".join((*link_hosts, *PRUNE_DANGLING_HOSTS)),
        help="comma-separated host ids (default: %s)" % ",".join((*link_hosts, *PRUNE_DANGLING_HOSTS)),
    )
    parser.add_argument("--apply", action="store_true", help="write changes; without it this is a dry-run report")
    parser.add_argument(
        "--replace-copies",
        action="store_true",
        help="also convert host-local legacy copies of catalog skills into links (quarantined first)",
    )
    parser.add_argument(
        "--prune-shared-links",
        action="store_true",
        help="remove redundant symlinks in shared-root hosts (opencode, cursor, jeo) pointing into ~/.agents/skills",
    )
    parser.add_argument(
        "--materialize-expanded",
        action="store_true",
        help="copy missing bundled expanded_skills from installed parent packs into ~/.agents/skills",
    )
    parser.add_argument(
        "--prune-quarantine",
        action="store_true",
        help="prune only stale quarantine backup directories without modifying host symlinks",
    )
    parser.add_argument(
        "--quarantine-keep",
        type=int,
        default=1,
        help="newest quarantine directories to retain when pruning (default: 1; set <0 to disable)",
    )
    parser.add_argument(
        "--quarantine-max-age-days",
        type=float,
        default=None,
        help="also prune quarantine directories older than this many days (beyond --quarantine-keep)",
    )
    args = parser.parse_args()

    plan: list[dict] = []
    shared: Path | None = None
    host_roots: dict[str, Path] = {}

    if not args.prune_quarantine:
        host_ids = [h.strip() for h in args.hosts.split(",") if h.strip()]
        unknown = [h for h in host_ids if h not in supported_hosts]
        if unknown:
            print("unknown hosts: %s (supported: %s)" % (", ".join(unknown), ", ".join(supported_hosts)), file=sys.stderr)
            return 2

        shared = shared_root()
        if not shared.is_dir():
            print(f"shared root missing: {shared}", file=sys.stderr)
            return 3
        catalog = catalog_names()
        retired = retired_names()
        host_roots = {h: supported_hosts[h].expanduser() for h in host_ids}
        if args.prune_shared_links:
            for h, p in SHARED_ROOT_HOSTS.items():
                host_roots.setdefault(h, p.expanduser())

        extra_slots: dict[str, Path] = {}
        if args.materialize_expanded:
            exp_actions, extra_slots = plan_expanded(shared, expanded_entries())
            plan.extend(exp_actions)
        for host, root in host_roots.items():
            if host in host_ids:
                if host in PRUNE_DANGLING_HOSTS:
                    plan.extend(plan_dangling_shared_links(host, root, shared))
                else:
                    plan.extend(plan_host(host, root, shared, catalog, args.replace_copies, extra_slots=extra_slots, retired=retired))
        if args.prune_shared_links:
            plan.extend(plan_shared_link_prune(shared, {h: supported_hosts[h] for h in SHARED_ROOT_HOSTS}))

    quarantine_actions = plan_quarantine_prune(args.quarantine_keep, args.quarantine_max_age_days)
    if not args.apply:
        plan.extend(quarantine_actions)

    quarantine_root = _allocate_quarantine_root() if args.apply else None
    results = []
    if args.apply:
        for item in plan:
            outcome = apply_action(item, host_roots, shared=shared, quarantine_root=quarantine_root)
            results.append({"host": item["host"], "name": item["name"], "action": item["action"], "outcome": outcome})
        # Recompute quarantine pruning after any replace-copy actions so the current run's backup is kept.
        post_quarantine_actions = plan_quarantine_prune(args.quarantine_keep, args.quarantine_max_age_days)
        for item in post_quarantine_actions:
            outcome = apply_action(item, host_roots, shared=shared, quarantine_root=quarantine_root)
            plan.append(item)
            results.append({"host": item["host"], "name": item["name"], "action": item["action"], "outcome": outcome})

    tally: dict[str, int] = {}
    for item in plan:
        tally[item["action"]] = tally.get(item["action"], 0) + 1
    report: dict = {"dry_run": not args.apply, "tally": tally, "actions": plan}
    if shared is not None:
        report["shared_root"] = str(shared)
    if args.apply:
        report["results"] = results
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
