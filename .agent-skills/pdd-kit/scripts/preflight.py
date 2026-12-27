#!/usr/bin/env python3
"""Offline, read-only, symlink-safe preflight inspector for pdd-kit.

Performs zero network requests, zero subprocess executions, zero filesystem
mutations, and zero reads of any file inside --project-dir (metadata only via
os.lstat / os.scandir / os.path.islink / os.path.realpath).
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import stat
import sys

PINNED_COMMIT = "74543c6415e80b6c2c367ef8100eaeee650cc80d"
PINNED_RELEASE = "0.0.20"
MAX_TOON_BYTES = 1536
MAX_MANIFEST_BYTES = 128 * 1024
MAX_SCAN_DEPTH = 3
MAX_SCAN_ENTRIES = 250

CORE_TOOLS = ("pdd-kit", "node", "npm", "git", "curl", "gh")
BACKEND_TOOLS = ("elan", "lake", "cargo", "verus", "lsc", "go", "gobra", "dotnet", "java")
AGENT_CLIS = ("atomic", "pi", "claude", "codex", "copilot", "droid", "gemini", "kiro-cli", "opencode", "amp")

REQUIRED_BUNDLE_FILES = (
    "SKILL.md",
    "SKILL.toon",
    "references/source.json",
    "references/upstream.md",
    "references/route-outs.md",
    "evals/evals.json",
)

SKIP_DIRS = {
    ".git", ".hg", ".svn", ".ssh", ".aws", ".azure", ".config",
    "node_modules", ".venv", "venv", "target", "dist", "build", "__pycache__",
}
SENSITIVE_EXACT = {
    ".netrc", ".npmrc", ".pypirc", ".git-credentials",
    "id_rsa", "id_ed25519", "id_ecdsa", "id_dsa",
}
SENSITIVE_STEM_RE = re.compile(
    r"(?:^|[-_.])(secret|secrets|credential|credentials|password|passwords|token|tokens|api[-_]?key|apikey|private[-_]?key)(?:$|[-_.])",
    re.I,
)
SENSITIVE_EXTS = (".pem", ".key", ".p12", ".pfx", ".kdbx", ".env")


class PreflightError(Exception):
    def __init__(self, code: str, exit_code: int = 2):
        super().__init__(code)
        self.code = code
        self.exit_code = exit_code


class StrictParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        raise PreflightError("invalid_arguments", 2)


def is_sensitive_name(name: str) -> bool:
    low = name.lower()
    if low in SENSITIVE_EXACT or low.startswith(".env") or low.endswith(SENSITIVE_EXTS) or ".env." in low:
        return True
    if low in {".git", ".ssh", ".aws", ".azure", ".config"}:
        return True
    stem = low.rsplit(".", 1)[0] if "." in low else low
    return bool(SENSITIVE_STEM_RE.search(stem))


def strip_trailing_sep(raw: str) -> str:
    stripped = raw.rstrip(os.sep)
    return stripped if stripped else raw


def safe_lstat(path: Path) -> os.stat_result | None:
    try:
        return os.lstat(path)
    except OSError:
        return None


def inspect_bundle(skill_root: Path) -> tuple[list[dict], bool]:
    checks: list[dict] = []
    ok = True
    for rel in REQUIRED_BUNDLE_FILES:
        target = skill_root / rel
        if os.path.islink(target):
            checks.append({"name": f"bundle:{rel}", "status": "blocked_symlink"})
            ok = False
            continue
        info = safe_lstat(target)
        if info is None or not stat.S_ISREG(info.st_mode):
            checks.append({"name": f"bundle:{rel}", "status": "missing"})
            ok = False
            continue
        if rel == "SKILL.toon":
            size = info.st_size
            status = "present" if 0 < size <= MAX_TOON_BYTES else "oversized"
            checks.append({"name": f"bundle:{rel}", "status": status, "bytes": size})
            if status != "present":
                ok = False
        elif rel == "references/source.json":
            if info.st_size > MAX_MANIFEST_BYTES:
                checks.append({"name": f"bundle:{rel}", "status": "oversized"})
                ok = False
                continue
            try:
                data = json.loads(target.read_text(encoding="utf-8"))
                valid = (
                    isinstance(data, dict)
                    and data.get("schema_version") == 1
                    and data.get("skill") == "pdd-kit"
                    and data.get("commit") == PINNED_COMMIT
                    and data.get("release") == PINNED_RELEASE
                    and isinstance(data.get("files"), list)
                    and len(data["files"]) >= 1
                )
                checks.append({"name": f"bundle:{rel}", "status": "present" if valid else "invalid"})
                if not valid:
                    ok = False
            except (OSError, ValueError, UnicodeError):
                checks.append({"name": f"bundle:{rel}", "status": "invalid"})
                ok = False
        else:
            checks.append({"name": f"bundle:{rel}", "status": "present" if info.st_size > 0 else "empty"})
            if info.st_size <= 0:
                ok = False
    return checks, ok


def discover_tools() -> dict[str, dict[str, bool]]:
    return {
        "core_tools": {name: (shutil.which(name) is not None) for name in CORE_TOOLS},
        "backend_tools": {name: (shutil.which(name) is not None) for name in BACKEND_TOOLS},
        "agent_clis": {name: (shutil.which(name) is not None) for name in AGENT_CLIS},
    }


def _record_escape(
    escape_paths: set[str],
    escape_labels: set[str],
    rel_posix: str,
    entry_name: str,
) -> None:
    escape_paths.add(rel_posix)
    if is_sensitive_name(entry_name) or any(is_sensitive_name(p) for p in rel_posix.split("/")):
        escape_labels.add("<sensitive-symlink>")
    else:
        escape_labels.add(rel_posix)


def inspect_project_metadata(raw_project_dir: str) -> tuple[dict, list[dict]]:
    """Inspect project readiness strictly via filesystem metadata (zero file reads)."""
    if not raw_project_dir or "\x00" in raw_project_dir:
        raise PreflightError("invalid_project_dir", 2)

    check_path = strip_trailing_sep(raw_project_dir)
    if os.path.islink(check_path):
        raise PreflightError("project_dir_is_symlink", 2)

    st = safe_lstat(Path(check_path))
    if st is None:
        raise PreflightError("project_dir_missing", 2)
    if not stat.S_ISDIR(st.st_mode):
        raise PreflightError("project_dir_not_directory", 2)

    project_root = Path(os.path.realpath(check_path))
    escape_paths: set[str] = set()
    escape_labels: set[str] = set()
    candidate_backends: set[str] = set()
    plan_md_count = 0
    research_md_count = 0
    scanned_entries = 0
    scan_truncated = False
    depth_limited = False

    def check_entry_symlink(full_path: Path, rel_posix: str, name: str) -> bool:
        """Return True if path is a symlink (never followed)."""
        if not os.path.islink(full_path):
            return False
        resolved = Path(os.path.realpath(full_path))
        if not resolved.is_relative_to(project_root):
            _record_escape(escape_paths, escape_labels, rel_posix, name)
        return True

    def exists_regular_nonsymlink(*parts: str) -> bool:
        cur = project_root
        for idx, part in enumerate(parts):
            cur = cur / part
            rel_posix = "/".join(parts[: idx + 1])
            if check_entry_symlink(cur, rel_posix, part):
                return False
            info = safe_lstat(cur)
            if info is None:
                return False
            if idx < len(parts) - 1 and not stat.S_ISDIR(info.st_mode):
                return False
            if idx == len(parts) - 1 and not stat.S_ISREG(info.st_mode):
                return False
        return True

    def exists_dir_nonsymlink(*parts: str) -> bool:
        cur = project_root
        for idx, part in enumerate(parts):
            cur = cur / part
            rel_posix = "/".join(parts[: idx + 1])
            if check_entry_symlink(cur, rel_posix, part):
                return False
            info = safe_lstat(cur)
            if info is None or not stat.S_ISDIR(info.st_mode):
                return False
        return True

    # Git repo indicator (metadata only; never descend into .git).
    git_entry = project_root / ".git"
    git_is_link = os.path.islink(git_entry)
    if git_is_link:
        resolved_git = Path(os.path.realpath(git_entry))
        if not resolved_git.is_relative_to(project_root):
            _record_escape(escape_paths, escape_labels, ".git", ".git")
        git_repo = False
    else:
        git_info = safe_lstat(git_entry)
        git_repo = git_info is not None and (stat.S_ISDIR(git_info.st_mode) or stat.S_ISREG(git_info.st_mode))

    # Bounded metadata walk across project_root (never follows symlinks, never reads files).
    stack: list[tuple[Path, str, int]] = [(project_root, "", 0)]
    while stack:
        cur_dir, rel_prefix, depth = stack.pop()
        if depth > MAX_SCAN_DEPTH:
            continue
        try:
            with os.scandir(cur_dir) as it:
                for entry in it:
                    if scanned_entries >= MAX_SCAN_ENTRIES:
                        scan_truncated = True
                        break
                    scanned_entries += 1
                    name = entry.name
                    rel_posix = f"{rel_prefix}/{name}" if rel_prefix else name
                    full_path = cur_dir / name

                    if check_entry_symlink(full_path, rel_posix, name):
                        continue

                    if name in SKIP_DIRS:
                        continue

                    if is_sensitive_name(name):
                        # Never inspect, read, or report sensitive filenames.
                        continue

                    try:
                        is_dir = entry.is_dir(follow_symlinks=False)
                        is_reg = entry.is_file(follow_symlinks=False)
                    except OSError:
                        continue

                    if is_dir:
                        if name.endswith(".model"):
                            candidate_backends.add("tla")
                        if depth < MAX_SCAN_DEPTH:
                            stack.append((full_path, rel_posix, depth + 1))
                        else:
                            depth_limited = True
                        continue

                    if not is_reg:
                        continue

                    low = name.lower()
                    if rel_posix.startswith("plans/") and low.endswith(".md") and name != "__plan__.md":
                        plan_md_count += 1
                    if rel_posix.startswith("research/") and low.endswith(".md") and name != "__research__.md":
                        research_md_count += 1

                    # Backend candidates inferred strictly from filenames/extensions.
                    if name in ("lakefile.lean", "lakefile.toml", "lean-toolchain") or low.endswith(".lean"):
                        candidate_backends.add("lean")
                    elif name == "Cargo.toml" or low.endswith(".rs"):
                        candidate_backends.add("verus")
                    elif name in ("package.json", "tsconfig.json") or low.endswith((".ts", ".tsx")):
                        candidate_backends.add("lemmascript")
                    elif name == "go.mod" or low.endswith((".go", ".gobra")):
                        candidate_backends.add("gobra")
                    elif low.endswith((".csproj", ".cs")):
                        candidate_backends.add("pulse-csharp")
                    elif low.endswith((".c", ".h")):
                        candidate_backends.add("pulse-c")
                    elif low.endswith(".tla"):
                        candidate_backends.add("tla")
                    elif low.endswith(".py") or name == "pyproject.toml":
                        candidate_backends.add("trusted-boundary-only")
        except OSError:
            continue

    plans_dir = exists_dir_nonsymlink("plans")
    plans_index = exists_regular_nonsymlink("plans", "__plan__.md")
    research_dir = exists_dir_nonsymlink("research")
    research_index = exists_regular_nonsymlink("research", "__research__.md")
    pdd_kit_dir = exists_dir_nonsymlink(".pdd-kit")
    backends_config = exists_regular_nonsymlink(".pdd-kit", "backends.json")
    progress_state = exists_regular_nonsymlink(".pdd-kit", "state", "progress.json")
    trust_gate = exists_regular_nonsymlink(".github", "pdd-kit", "trust-gate.mjs")

    escape_count = len(escape_paths)
    sorted_labels = sorted(escape_labels)
    if escape_count > 0:
        containment_status = "blocked"
    elif depth_limited or scan_truncated:
        containment_status = "partial"
    else:
        containment_status = "ok"
    initialized = any((plans_index, research_index, backends_config, progress_state, trust_gate))

    project_info = {
        "git_repo": git_repo,
        "initialized": initialized,
        "plans_dir": plans_dir,
        "plans_index": plans_index,
        "plan_md_count": plan_md_count,
        "research_dir": research_dir,
        "research_index": research_index,
        "research_md_count": research_md_count,
        "pdd_kit_dir": pdd_kit_dir,
        "backends_config": backends_config,
        "progress_state": progress_state,
        "trust_gate": trust_gate,
        "candidate_backends": sorted(candidate_backends),
        "symlink_escapes_detected": escape_count,
        "symlink_escape_labels": sorted_labels,
        "scan_entries_inspected": scanned_entries,
        "scan_truncated": scan_truncated,
        "depth_limited": depth_limited,
    }

    checks = [
        {"name": "project:git_repo", "status": "present" if git_repo else "missing"},
        {"name": "project:plans_index", "status": "present" if plans_index else "missing"},
        {"name": "project:research_index", "status": "present" if research_index else "missing"},
        {"name": "project:backends_config", "status": "present" if backends_config else "missing"},
        {"name": "project:progress_state", "status": "present" if progress_state else "missing"},
        {"name": "project:trust_gate", "status": "present" if trust_gate else "missing"},
        {
            "name": "project:symlink_containment",
            "status": containment_status,
            "escapes": escape_count,
            "depth_limited": depth_limited,
            "scan_truncated": scan_truncated,
        },
    ]
    return project_info, checks


def emit(payload: dict, as_json: bool) -> None:
    try:
        if as_json:
            print(json.dumps(payload, sort_keys=True))
        else:
            print(f'{payload["status"]}: offline pdd-kit preflight; runtime_verified=false; file_contents_read=false')
            for check in payload["checks"]:
                print(f'{check["name"]}: {check["status"]}')
            for warning in payload["warnings"]:
                print(f"warning: {warning}")
        sys.stdout.flush()
    except OSError:
        os._exit(2)


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    as_json = "--json" in argv
    result: dict = {
        "skill": "pdd-kit",
        "scope": "offline-pdd-kit-preflight",
        "status": "error",
        "pinned_release": PINNED_RELEASE,
        "pinned_commit": PINNED_COMMIT,
        "runtime_verified": False,
        "mutations_performed": False,
        "file_contents_read": False,
        "checks": [],
        "warnings": [
            "Tool discovery checks PATH metadata only; no binaries were executed and no versions were verified.",
            "Project inspection used metadata only (os.lstat/os.scandir); zero project file contents were read.",
        ],
    }
    parser = StrictParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--json", action="store_true", help="emit JSON without local absolute paths or file contents")
    parser.add_argument("--project-dir", default=".", help="project directory to inspect read-only (default: .)")
    try:
        args = parser.parse_args(argv)
        skill_root = Path(__file__).resolve().parent.parent
        bundle_checks, bundle_ok = inspect_bundle(skill_root)
        result["checks"].extend(bundle_checks)
        result["tools"] = discover_tools()
        project_info, project_checks = inspect_project_metadata(args.project_dir)
        result["project"] = project_info
        result["checks"].extend(project_checks)

        if project_info["symlink_escapes_detected"] > 0:
            result["status"] = "blocked"
            result["warnings"].append("Detected symlink(s) escaping --project-dir; targets were not followed or printed.")
            emit(result, as_json)
            return 2

        if not bundle_ok:
            result["status"] = "blocked"
            emit(result, as_json)
            return 1

        if project_info["scan_truncated"]:
            result["warnings"].append(f"Directory scan capped at {MAX_SCAN_ENTRIES} entries (depth {MAX_SCAN_DEPTH}); symlink containment is partial.")
        if project_info["depth_limited"]:
            result["warnings"].append(f"Directory scan reached max depth {MAX_SCAN_DEPTH}; symlink containment is partial.")

        result["status"] = "ok"
        emit(result, as_json)
        return 0
    except PreflightError as exc:
        result["status"] = "error"
        result["checks"].append({"name": "input", "status": "blocked", "code": exc.code})
        emit(result, as_json)
        return exc.exit_code
    except OSError:
        result["status"] = "error"
        result["checks"].append({"name": "filesystem", "status": "blocked", "code": "filesystem_unavailable"})
        emit(result, as_json)
        return 2


if __name__ == "__main__":
    main_code = main()
    raise SystemExit(main_code)
