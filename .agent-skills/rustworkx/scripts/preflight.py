#!/usr/bin/env python3
"""Offline, read-only, symlink-safe preflight inspector for rustworkx projects.

Invariants:
  - Zero network access (no socket/http/urllib imports).
  - Zero subprocess execution (PATH lookup via shutil.which only).
  - Zero filesystem writes or mutations.
  - Rejects symlinked --project-dir (exit 2) and skips any symlinked manifest
    file or path resolving outside --project-dir without opening it.
  - Inspects only an explicit 5-file manifest allowlist and emits only presence
    plus strictly sanitized version specs for 7 allowlisted packages. Never
    reads .env/key/secret files and never dumps raw file contents or local paths.
"""
from __future__ import annotations

import argparse
import configparser
import errno
import importlib.metadata
import json
import os
from pathlib import Path
import re
import shutil
import stat
import sys

try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:  # pragma: no cover - Python 3.10 fallback
    tomllib = None  # type: ignore[assignment]

MAX_MANIFEST_BYTES = 512 * 1024
MAX_TOON_BYTES = 1536
EXPECTED_COMMIT = "736a1bc382ef15a4c864b068d433436fb6dfaf5d"
EXPECTED_RELEASE_TAG = "0.18.1"
EXPECTED_LICENSE = "Apache-2.0"

ALLOWED_MANIFESTS = (
    "pyproject.toml",
    "requirements.txt",
    "requirements-dev.txt",
    "setup.cfg",
    "Cargo.toml",
)
PYTHON_PACKAGES = ("rustworkx", "networkx", "numpy", "matplotlib", "pillow")
RUST_CRATES = ("rustworkx-core", "petgraph")
TOOLCHAIN_BINS = ("python3", "pip", "uv", "rustc", "cargo", "dot")
REQUIRED_REFS = (
    "references/source.json",
    "references/python-api-and-migration.md",
    "references/rust-core-and-petgraph.md",
    "references/algorithms-and-patterns.md",
    "references/route-outs.md",
    "evals/evals.json",
)

PY_VERSION_SPEC_RE = re.compile(
    r"^(?:\*|(?:===|[<>=!~]=|[<>^~])?[0-9][0-9A-Za-z.*+-]*)"
    r"(?:,(?:===|[<>=!~]=|[<>^~])?[0-9][0-9A-Za-z.*+-]*)*$"
)
CARGO_VERSION_SPEC_RE = re.compile(
    r"^(?:\*|[<>=~^]*\d[0-9A-Za-z.*+-]*)(?:,[<>=~^]*\d[0-9A-Za-z.*+-]*)*$"
)
DIST_VERSION_RE = re.compile(r"^[0-9][0-9A-Za-z.*+-]{0,47}$")

_CLAUSE = r"(?:===|[<>=!~]=|[<>])\s*[0-9][^\s,;#\"')]*"
REQ_LINE_RE = re.compile(
    r"^\s*([A-Za-z0-9][A-Za-z0-9_.-]*)\s*(?:\[[^\]]*\])?\s*\(?\s*"
    rf"({_CLAUSE}(?:\s*,\s*{_CLAUSE})*)?"
)
CARGO_KV_RE = re.compile(
    r"^\s*([A-Za-z0-9_-]+)\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|\{([^}]*)\})"
)
CARGO_VER_FIELD_RE = re.compile(r"\bversion\s*=\s*[\"']([^\"']+)[\"']")
CARGO_PKG_FIELD_RE = re.compile(r"\bpackage\s*=\s*[\"']([^\"']+)[\"']")
DEP_HEADER_RE = re.compile(r"^\s*\[([^\]]+)\]\s*$")


class PreflightError(Exception):
    def __init__(self, code: str, exit_code: int = 2) -> None:
        self.code = code
        self.exit_code = exit_code


class StrictParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:  # pragma: no cover - defensive
        raise PreflightError("invalid_arguments", 2)


def sanitize_py_version(raw: object) -> str | None:
    if not isinstance(raw, str):
        return None
    cleaned = raw.strip().replace(" ", "")
    if not cleaned or len(cleaned) > 48 or not PY_VERSION_SPEC_RE.fullmatch(cleaned):
        return None
    return cleaned


def sanitize_cargo_version(raw: object) -> str | None:
    if not isinstance(raw, str):
        return None
    cleaned = raw.strip().replace(" ", "")
    if not cleaned or len(cleaned) > 48 or not CARGO_VERSION_SPEC_RE.fullmatch(cleaned):
        return None
    return cleaned


def sanitize_dist_version(raw: object) -> str | None:
    if not isinstance(raw, str):
        return None
    cleaned = raw.strip()
    if not cleaned or not DIST_VERSION_RE.fullmatch(cleaned):
        return None
    return cleaned


def normalize_py_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name.strip().lower())


def read_regular_file_safe(project_root: Path, filename: str) -> tuple[bytes | None, str | None]:
    """Read an allowlisted direct-child file safely without following symlinks.

    Returns (content_bytes, reject_reason). (None, None) means file does not exist.
    """
    if filename not in ALLOWED_MANIFESTS:
        return None, "not_allowlisted"
    candidate = project_root / filename
    try:
        st = os.lstat(candidate)
    except FileNotFoundError:
        return None, None
    except OSError:
        return None, "unreadable"
    if stat.S_ISLNK(st.st_mode):
        return None, "symlink_rejected"
    try:
        resolved = candidate.resolve(strict=True)
    except OSError:
        return None, "unresolvable_path"
    if not resolved.is_relative_to(project_root):
        return None, "outside_project_root"
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    try:
        fd = os.open(candidate, flags)
    except OSError as exc:
        if exc.errno == errno.ELOOP:
            return None, "symlink_rejected"
        if exc.errno == errno.ENOENT:
            return None, None
        return None, "unreadable"
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode):
            return None, "not_regular_file"
        if info.st_size > MAX_MANIFEST_BYTES:
            return None, "file_too_large"
        chunks: list[bytes] = []
        total = 0
        while True:
            chunk = os.read(fd, min(65536, MAX_MANIFEST_BYTES + 1 - total))
            if not chunk:
                return b"".join(chunks), None
            chunks.append(chunk)
            total += len(chunk)
            if total > MAX_MANIFEST_BYTES:
                return None, "file_too_large"
    finally:
        os.close(fd)


def _record_py_dep(target: dict[str, dict], dep_str: str, source: str) -> None:
    cleaned = dep_str.split("#", 1)[0].split(";", 1)[0].strip()
    if not cleaned:
        return
    match = REQ_LINE_RE.match(cleaned)
    if not match:
        return
    name = normalize_py_name(match.group(1))
    if name not in PYTHON_PACKAGES:
        return
    spec = sanitize_py_version(match.group(2)) if match.group(2) else None
    entry = target[name]
    entry["declared"] = True
    if source not in entry["sources"]:
        entry["sources"].append(source)
    if spec and spec not in entry["specs"]:
        entry["specs"].append(spec)


def _record_poetry_dep(target: dict[str, dict], pkg: str, raw_spec: object, source: str) -> None:
    norm = normalize_py_name(pkg)
    if norm not in PYTHON_PACKAGES:
        return
    raw_ver = raw_spec if isinstance(raw_spec, str) else (
        raw_spec.get("version") if isinstance(raw_spec, dict) else None
    )
    spec = sanitize_py_version(raw_ver)
    entry = target[norm]
    entry["declared"] = True
    if source not in entry["sources"]:
        entry["sources"].append(source)
    if spec and spec not in entry["specs"]:
        entry["specs"].append(spec)


def _record_rust_dep(target: dict[str, dict], crate: str, raw_ver: object, source: str) -> None:
    norm = crate.strip().lower().replace("_", "-")
    if norm not in RUST_CRATES:
        return
    spec = sanitize_cargo_version(raw_ver)
    entry = target[norm]
    entry["declared"] = True
    if source not in entry["sources"]:
        entry["sources"].append(source)
    if spec and spec not in entry["specs"]:
        entry["specs"].append(spec)


def parse_pyproject_toml(text: str, py_deps: dict[str, dict]) -> str | None:
    if tomllib is not None:
        try:
            data = tomllib.loads(text)
        except (ValueError, RecursionError):
            return "parse_error"
        if not isinstance(data, dict):
            return "parse_error"
        project = data.get("project")
        if isinstance(project, dict):
            deps = project.get("dependencies")
            if isinstance(deps, list):
                for item in deps:
                    if isinstance(item, str):
                        _record_py_dep(py_deps, item, "pyproject.toml")
            opt_deps = project.get("optional-dependencies")
            if isinstance(opt_deps, dict):
                for group_items in opt_deps.values():
                    if isinstance(group_items, list):
                        for item in group_items:
                            if isinstance(item, str):
                                _record_py_dep(py_deps, item, "pyproject.toml")
        dep_groups = data.get("dependency-groups")
        if isinstance(dep_groups, dict):
            for group_items in dep_groups.values():
                if isinstance(group_items, list):
                    for item in group_items:
                        if isinstance(item, str):
                            _record_py_dep(py_deps, item, "pyproject.toml")
        tool = data.get("tool")
        poetry = tool.get("poetry") if isinstance(tool, dict) else None
        if isinstance(poetry, dict):
            for sec_name in ("dependencies", "dev-dependencies"):
                sec = poetry.get(sec_name)
                if isinstance(sec, dict):
                    for pkg, spec in sec.items():
                        _record_poetry_dep(py_deps, pkg, spec, "pyproject.toml")
            groups = poetry.get("group")
            if isinstance(groups, dict):
                for grp in groups.values():
                    gdeps = grp.get("dependencies") if isinstance(grp, dict) else None
                    if isinstance(gdeps, dict):
                        for pkg, spec in gdeps.items():
                            _record_poetry_dep(py_deps, pkg, spec, "pyproject.toml")
        return None

    # Python 3.10 conservative fallback
    in_poetry_deps = False
    for line in text.splitlines():
        clean = line.split("#", 1)[0].strip()
        hm = DEP_HEADER_RE.match(clean)
        if hm:
            hdr = hm.group(1).strip().lower()
            in_poetry_deps = (
                hdr in {"tool.poetry.dependencies", "tool.poetry.dev-dependencies"}
                or (hdr.startswith("tool.poetry.group.") and hdr.endswith(".dependencies"))
            )
            continue
        if in_poetry_deps:
            m = CARGO_KV_RE.match(clean)
            if m:
                pkg = m.group(1)
                ver = m.group(2) or m.group(3)
                if ver is None and m.group(4):
                    vm = CARGO_VER_FIELD_RE.search(m.group(4))
                    ver = vm.group(1) if vm else None
                _record_poetry_dep(py_deps, pkg, ver, "pyproject.toml")
            continue
        for quoted in re.findall(r"[\"']([^\"']{1,120})[\"']", clean):
            _record_py_dep(py_deps, quoted, "pyproject.toml")
    return None


def parse_requirements_text(text: str, source: str, py_deps: dict[str, dict]) -> None:
    for line in text.splitlines():
        stripped = line.split("#", 1)[0].strip()
        if not stripped or stripped.startswith("-"):
            continue
        _record_py_dep(py_deps, stripped, source)


def parse_setup_cfg(text: str, py_deps: dict[str, dict]) -> str | None:
    parser = configparser.ConfigParser(interpolation=None)
    try:
        parser.read_string(text)
    except (configparser.Error, RecursionError):
        return "parse_error"

    if parser.has_section("options"):
        for key in ("install_requires", "setup_requires"):
            if parser.has_option("options", key):
                raw_val = parser.get("options", key)
                for line in raw_val.splitlines():
                    stripped = line.split("#", 1)[0].strip()
                    if stripped:
                        _record_py_dep(py_deps, stripped, "setup.cfg")
    if parser.has_section("options.extras_require"):
        for _key, raw_val in parser.items("options.extras_require"):
            for line in raw_val.splitlines():
                stripped = line.split("#", 1)[0].strip()
                if stripped:
                    _record_py_dep(py_deps, stripped, "setup.cfg")
    return None


def parse_cargo_toml(text: str, rust_deps: dict[str, dict]) -> str | None:
    if tomllib is not None:
        try:
            data = tomllib.loads(text)
        except (ValueError, RecursionError):
            return "parse_error"
        if not isinstance(data, dict):
            return "parse_error"
        sections: list[dict] = []
        for key in ("dependencies", "dev-dependencies", "build-dependencies"):
            sec = data.get(key)
            if isinstance(sec, dict):
                sections.append(sec)
        workspace = data.get("workspace")
        if isinstance(workspace, dict) and isinstance(workspace.get("dependencies"), dict):
            sections.append(workspace["dependencies"])
        target_tbl = data.get("target")
        if isinstance(target_tbl, dict):
            for cfg_tbl in target_tbl.values():
                if isinstance(cfg_tbl, dict):
                    for key in ("dependencies", "dev-dependencies", "build-dependencies"):
                        sec = cfg_tbl.get(key)
                        if isinstance(sec, dict):
                            sections.append(sec)
        for sec in sections:
            for crate, spec in sec.items():
                if isinstance(spec, dict):
                    pkg_name = spec.get("package") if isinstance(spec.get("package"), str) else crate
                    ver = spec.get("version")
                else:
                    pkg_name = crate
                    ver = spec if isinstance(spec, str) else None
                _record_rust_dep(rust_deps, pkg_name, ver, "Cargo.toml")
        return None

    # Python 3.10 fallback
    in_dep_section = False
    for line in text.splitlines():
        clean = line.split("#", 1)[0].strip()
        if not clean:
            continue
        hm = DEP_HEADER_RE.match(clean)
        if hm:
            hdr = hm.group(1).strip().lower()
            in_dep_section = (
                hdr in {"dependencies", "dev-dependencies", "build-dependencies", "workspace.dependencies"}
                or hdr.endswith((".dependencies", ".dev-dependencies", ".build-dependencies"))
            )
            continue
        if not in_dep_section:
            continue
        m = CARGO_KV_RE.match(clean)
        if not m:
            continue
        crate = m.group(1)
        ver = m.group(2) or m.group(3)
        if ver is None and m.group(4):
            pm = CARGO_PKG_FIELD_RE.search(m.group(4))
            if pm:
                crate = pm.group(1)
            vm = CARGO_VER_FIELD_RE.search(m.group(4))
            ver = vm.group(1) if vm else None
        _record_rust_dep(rust_deps, crate, ver, "Cargo.toml")
    return None


def inspect_python_env(project_root: Path) -> dict[str, dict]:
    safe_paths: list[str] = []
    for entry in sys.path:
        if not entry:
            continue
        try:
            resolved = Path(entry).resolve()
        except OSError:
            continue
        if resolved == project_root:
            continue
        safe_paths.append(entry)

    installed: dict[str, str] = {}
    try:
        for dist in importlib.metadata.distributions(path=safe_paths):
            raw_name = dist.metadata.get("Name") if dist.metadata else None
            if not raw_name:
                continue
            norm = normalize_py_name(raw_name)
            if norm in PYTHON_PACKAGES and norm not in installed:
                ver = sanitize_dist_version(dist.version)
                installed[norm] = ver if ver is not None else "unknown"
    except OSError:
        pass

    result: dict[str, dict] = {}
    for pkg in PYTHON_PACKAGES:
        ver = installed.get(pkg)
        result[pkg] = {"installed": ver is not None, "version": ver}
    return result


def inspect_bundle() -> dict:
    skill_root = Path(__file__).resolve().parent.parent
    skill_md = skill_root / "SKILL.md"
    toon_path = skill_root / "SKILL.toon"
    source_json_path = skill_root / "references" / "source.json"

    files_present: dict[str, bool] = {
        "SKILL.md": skill_md.is_file() and not os.path.islink(skill_md),
        "SKILL.toon": toon_path.is_file() and not os.path.islink(toon_path),
    }
    for rel in REQUIRED_REFS:
        target = skill_root / rel
        files_present[rel] = target.is_file() and not os.path.islink(target)

    toon_bytes = toon_path.stat().st_size if files_present["SKILL.toon"] else 0
    toon_ok = files_present["SKILL.toon"] and 0 < toon_bytes <= MAX_TOON_BYTES

    pin_ok = False
    file_digest_count = 0
    if files_present["references/source.json"]:
        try:
            src_data = json.loads(source_json_path.read_text(encoding="utf-8"))
            pin_ok = (
                isinstance(src_data, dict)
                and src_data.get("commit") == EXPECTED_COMMIT
                and src_data.get("release_tag") == EXPECTED_RELEASE_TAG
                and src_data.get("license") == EXPECTED_LICENSE
            )
            if isinstance(src_data.get("files"), list):
                file_digest_count = len(src_data["files"])
        except (OSError, ValueError):
            pin_ok = False

    return {
        "all_files_present": all(files_present.values()),
        "toon_bytes": toon_bytes,
        "toon_within_limit": toon_ok,
        "source_pin_valid": pin_ok,
        "source_file_digest_count": file_digest_count,
        "files": files_present,
    }


def resolve_project_dir(raw_arg: str) -> Path:
    if not raw_arg or "\x00" in raw_arg:
        raise PreflightError("invalid_project_dir", 2)
    try:
        candidate = Path(raw_arg).expanduser()
    except RuntimeError as exc:
        raise PreflightError("invalid_project_dir", 2) from exc
    # Reject explicit symlinked --project-dir before resolving.
    if os.path.islink(raw_arg) or os.path.islink(candidate):
        raise PreflightError("project_dir_symlink_rejected", 2)
    if not os.path.lexists(candidate):
        raise PreflightError("project_dir_missing", 2)
    try:
        resolved = candidate.resolve(strict=True)
    except OSError as exc:
        raise PreflightError("project_dir_unreadable", 2) from exc
    if not resolved.is_dir():
        raise PreflightError("project_dir_not_directory", 2)
    return resolved


def run_preflight(project_dir_arg: str) -> dict:
    project_root = resolve_project_dir(project_dir_arg)

    py_deps: dict[str, dict] = {
        pkg: {"declared": False, "sources": [], "specs": []} for pkg in PYTHON_PACKAGES
    }
    rust_deps: dict[str, dict] = {
        crate: {"declared": False, "sources": [], "specs": []} for crate in RUST_CRATES
    }
    manifests_found: list[str] = []
    entries_rejected: list[dict[str, str]] = []
    warnings: list[str] = []
    has_unusable_input = False

    dir_readable = True
    try:
        dir_fd = os.open(project_root, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    except OSError:
        dir_readable = False
        has_unusable_input = True
        entries_rejected.append({"file": ".", "reason": "unreadable"})
        warnings.append("Project directory is unreadable; manifest inspection incomplete.")
    else:
        os.close(dir_fd)

    if dir_readable:
        for filename in ALLOWED_MANIFESTS:
            raw, reason = read_regular_file_safe(project_root, filename)
            if reason is not None:
                entries_rejected.append({"file": filename, "reason": reason})
                warnings.append(f"Skipped {filename}: {reason}")
                if reason == "unreadable":
                    has_unusable_input = True
                continue
            if raw is None:
                continue
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                entries_rejected.append({"file": filename, "reason": "parse_error"})
                warnings.append(f"Parse error in {filename}: non-UTF-8 encoding")
                has_unusable_input = True
                continue

            parse_err: str | None = None
            if filename == "pyproject.toml":
                parse_err = parse_pyproject_toml(text, py_deps)
            elif filename in ("requirements.txt", "requirements-dev.txt"):
                parse_requirements_text(text, filename, py_deps)
            elif filename == "setup.cfg":
                parse_err = parse_setup_cfg(text, py_deps)
            elif filename == "Cargo.toml":
                parse_err = parse_cargo_toml(text, rust_deps)

            if parse_err is not None:
                entries_rejected.append({"file": filename, "reason": parse_err})
                warnings.append(f"Parse error in {filename}: malformed syntax or excessive nesting")
                has_unusable_input = True
                continue
            manifests_found.append(filename)

    toolchains = {name: (shutil.which(name) is not None) for name in TOOLCHAIN_BINS}
    py_env = inspect_python_env(project_root)
    bundle = inspect_bundle()

    detected_tracks: list[str] = []
    if any(info["declared"] for info in py_deps.values()) or any(
        name in manifests_found for name in ("pyproject.toml", "requirements.txt", "requirements-dev.txt", "setup.cfg")
    ):
        detected_tracks.append("python")
    if any(info["declared"] for info in rust_deps.values()) or "Cargo.toml" in manifests_found:
        detected_tracks.append("rust")

    viz = {
        "mpl_draw_ready": bool(py_env["matplotlib"]["installed"]),
        "graphviz_draw_ready": bool(py_env["pillow"]["installed"] and toolchains["dot"]),
        "pillow_installed": bool(py_env["pillow"]["installed"]),
        "graphviz_dot_present": bool(toolchains["dot"]),
    }

    next_steps: list[str] = []
    if has_unusable_input:
        next_steps.append("Resolve reported unreadable or parse_error warnings and re-run preflight.")
    if not py_env["rustworkx"]["installed"] and ("python" in detected_tracks or (not detected_tracks and not has_unusable_input)):
        next_steps.append("Install Python package with pip install rustworkx or uv add rustworkx (requires Python >=3.10 and numpy>=1.16.0,<3).")
    if py_deps["networkx"]["declared"] or py_env["networkx"]["installed"]:
        next_steps.append("Review references/python-api-and-migration.md before migrating NetworkX code (multigraph=True default, integer indices, payload vs index methods).")
    if "rust" in detected_tracks and not rust_deps["rustworkx-core"]["declared"] and not has_unusable_input:
        next_steps.append("Add rustworkx-core = \"0.18.1\" (edition 2024, MSRV 1.85; reuse rustworkx_core::petgraph; no optional Cargo features in 0.18.1).")
    if rust_deps["rustworkx-core"]["declared"] or rust_deps["petgraph"]["declared"]:
        next_steps.append("Review references/rust-core-and-petgraph.md and confirm petgraph 0.8 compatibility via rustworkx_core::petgraph re-export.")
    if not viz["mpl_draw_ready"] and not viz["graphviz_draw_ready"]:
        next_steps.append("Optional visualization: install 'rustworkx[mpl]' for mpl_draw or 'rustworkx[graphviz]' + Graphviz for graphviz_draw.")
    if not next_steps:
        next_steps.append("Read references/algorithms-and-patterns.md for verified 0.18.1 APIs, Rayon parallel_threshold tuning, and safe JSON/GraphML serialization.")

    warnings.append("Offline metadata check only; tool presence does not verify runtime versions or execution.")

    return {
        "skill": "rustworkx",
        "status": "ok",
        "offline": True,
        "read_only": True,
        "runtime_verified": False,
        "pinned_upstream": {
            "repository": "Qiskit/rustworkx",
            "release_tag": EXPECTED_RELEASE_TAG,
            "commit": EXPECTED_COMMIT,
            "license": EXPECTED_LICENSE,
        },
        "bundle": bundle,
        "toolchains": toolchains,
        "python_environment": py_env,
        "project": {
            "manifests_found": manifests_found,
            "entries_rejected": entries_rejected,
            "python_deps": py_deps,
            "rust_deps": rust_deps,
            "detected_tracks": detected_tracks,
        },
        "visualization_readiness": viz,
        "next_steps": next_steps,
        "warnings": warnings,
    }


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    as_json = "--json" in argv
    parser = StrictParser(description=__doc__, allow_abbrev=False)
    parser.add_argument(
        "--project-dir",
        default=".",
        help="Target non-symlink project directory to inspect offline (default: .)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit structured JSON without local paths or file contents.",
    )
    try:
        args = parser.parse_args(argv)
        result = run_preflight(args.project_dir)
        if as_json:
            print(json.dumps(result, indent=2, sort_keys=True))
        else:
            print(f"rustworkx preflight: {result['status']} (offline=True, read_only=True, runtime_verified=False)")
            print(f"tracks: {', '.join(result['project']['detected_tracks']) or 'none'}")
            print(f"manifests: {', '.join(result['project']['manifests_found']) or 'none'}")
            if result["project"]["entries_rejected"]:
                print(f"rejected_entries: {len(result['project']['entries_rejected'])}")
            for step in result["next_steps"]:
                print(f"- {step}")
        return 0
    except PreflightError as exc:
        err_payload = {
            "skill": "rustworkx",
            "status": "error",
            "error": exc.code,
            "offline": True,
            "read_only": True,
            "runtime_verified": False,
        }
        if as_json:
            print(json.dumps(err_payload, indent=2, sort_keys=True))
        else:
            print(f"rustworkx preflight: error ({exc.code})", file=sys.stderr)
        return exc.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
