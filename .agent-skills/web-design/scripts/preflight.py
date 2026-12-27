#!/usr/bin/env python3
"""Offline read-only preflight validator for web-design bundle integrity and project spec readiness.

Checks without executing arbitrary commands, touching the network, or writing files:
  1. Skill bundle integrity (SKILL.md, SKILL.toon <= 1536B, evals.json >= 4 cases, 6 references).
  2. Passive local tool discovery via PATH lookup (no execution, no version probing).
  3. Optional --project <abs-nonsymlink-dir> inspection for DESIGN.md, CSS/JSON design tokens,
     and responsive viewport/breakpoint configuration.
"""
from __future__ import annotations

import argparse
import errno
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import sys

MAX_FILE_BYTES = 512 * 1024
MAX_TOON_BYTES = 1536
REQUIRED_REFERENCES = (
    "enterprise-design-systems.md",
    "design-tokens-blueprint.md",
    "visual-verification-loop.md",
    "family-routing.md",
    "skill-catalog.md",
    "route-outs.md",
)
DISCOVERED_TOOLS = ("python3", "node", "npx", "playwright", "agent-browser")
BLOCKED_PARTS = {
    ".git", ".ssh", ".aws", ".azure", ".config", ".netrc", ".npmrc",
    ".pypirc", ".git-credentials", "id_rsa", "id_ed25519",
}
SENSITIVE_STEMS = {
    "credential", "credentials", "secret", "secrets", "password",
    "passwords", "token", "tokens", "api_key", "api-key", "apikey",
}

DESIGN_MD_CANDIDATES = (
    "DESIGN.md",
    "docs/DESIGN.md",
    ".stitch/DESIGN.md",
)
TOKEN_FILE_CANDIDATES = (
    "tokens.json",
    "design-tokens.json",
    "src/tokens.json",
    "tokens.css",
    "design-tokens.css",
    "styles/tokens.css",
    "src/styles/tokens.css",
    "src/tokens.css",
    "app/globals.css",
    "src/app/globals.css",
    "src/index.css",
    "src/app.css",
    "styles/globals.css",
    "style.css",
    "styles.css",
    "tailwind.config.js",
    "tailwind.config.ts",
    "tailwind.config.mjs",
    "tailwind.config.cjs",
)
VIEWPORT_FILE_CANDIDATES = (
    "index.html",
    "public/index.html",
    "src/index.html",
    "app/layout.tsx",
    "src/app/layout.tsx",
    "pages/_document.tsx",
)

CSS_TOKEN_PREFIXES = ("font", "color", "space", "grid", "radius", "shadow", "size")
CSS_TOKEN_RE = re.compile(r"--(font|color|space|grid|radius|shadow|size)-[a-z0-9_-]+\s*:", re.I)
JSON_TOKEN_KEYS = {
    "font": "font",
    "fonts": "font",
    "typography": "font",
    "color": "color",
    "colors": "color",
    "space": "space",
    "spacing": "space",
    "grid": "grid",
    "radius": "radius",
    "radii": "radius",
    "shadow": "shadow",
    "shadows": "shadow",
    "elevation": "shadow",
    "size": "size",
    "sizes": "size",
    "breakpoint": "breakpoint",
    "breakpoints": "breakpoint",
}
DESIGN_MD_SECTION_PATTERNS = {
    "design_system": re.compile(r"(apple hig|material design 3|fluent 2|ibm carbon|design system)", re.I),
    "typography": re.compile(r"\b(typography|type scale|font)\b", re.I),
    "color": re.compile(r"\b(color|contrast|dark theme|dark mode)\b", re.I),
    "spacing": re.compile(r"\b(spacing|4px|8px|grid)\b", re.I),
    "breakpoints": re.compile(r"\b(breakpoint|responsive|mobile|tablet|desktop)\b", re.I),
    "verification": re.compile(r"\b(1440|768|390|viewport|verification|audit)\b", re.I),
}
VIEWPORT_META_RE = re.compile(
    r"(name\s*=\s*['\"]viewport['\"]|width\s*=\s*device-width|export\s+const\s+viewport\b)",
    re.I,
)
RESPONSIVE_RULE_RE = re.compile(
    r"(@media\s*\(|@container\b|\bbreakpoints?\b|\bscreens\s*:\s*\{|\b(390|600|672|768|840|1056|1440)px\b)",
    re.I,
)


class CheckError(Exception):
    def __init__(self, code: str, exit_code: int = 2):
        self.code = code
        self.exit_code = exit_code


class OutputError(Exception):
    pass


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        raise CheckError("invalid_arguments", 2)


ALLOWED_DESIGN_TOKEN_FILENAMES = frozenset({"tokens.css", "tokens.json"})


def validate_safe_rel(value: str, *, allow_design_token_file: bool = False) -> tuple[str, ...]:
    path = PurePosixPath(value)
    if not path.parts or path.is_absolute() or str(path) != value or any(p in (".", "..") for p in path.parts):
        raise CheckError("invalid_public_path", 2)
    for idx, part in enumerate(path.parts):
        low = part.lower()
        stem = low.split(".", 1)[0]
        is_allowed_token_leaf = (
            allow_design_token_file
            and idx == len(path.parts) - 1
            and low in ALLOWED_DESIGN_TOKEN_FILENAMES
        )
        if (
            low in BLOCKED_PARTS
            or (stem in SENSITIVE_STEMS and not is_allowed_token_leaf)
            or low.startswith(".env")
            or low.endswith((".pem", ".key", ".p12", ".pfx"))
        ):
            raise CheckError("sensitive_path_not_allowed", 2)
    return path.parts


def open_directory_fd(raw_path: str) -> int:
    """Open every directory component from root without following symlinks."""
    path = Path(raw_path)
    if not path.is_absolute() or ".." in path.parts:
        raise CheckError("absolute_nonsymlink_path_required", 2)
    if not hasattr(os, "O_NOFOLLOW") or os.open not in os.supports_dir_fd:
        raise CheckError("secure_posix_traversal_unavailable", 2)
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    fd = os.open(path.anchor, flags)
    try:
        for part in path.parts[1:]:
            child = os.open(part, flags, dir_fd=fd)
            os.close(fd)
            fd = child
        return fd
    except OSError as exc:
        os.close(fd)
        if exc.errno == errno.ENOENT:
            raise CheckError("directory_missing", 1) from None
        raise CheckError("directory_unsafe_or_unreadable", 2) from None


def read_regular_optional(
    root_fd: int,
    rel_path: str,
    limit: int = MAX_FILE_BYTES,
    *,
    allow_design_token_file: bool = False,
) -> bytes | None:
    """Read a regular non-symlink file relative to root_fd; return None if missing."""
    parts = validate_safe_rel(rel_path, allow_design_token_file=allow_design_token_file)
    fd = os.dup(root_fd)
    try:
        for part in parts[:-1]:
            try:
                child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            except OSError as exc:
                if exc.errno in (errno.ENOENT, errno.ENOTDIR):
                    return None
                raise CheckError("file_unsafe_or_unreadable", 2) from None
            os.close(fd)
            fd = child
        try:
            file_fd = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
        except OSError as exc:
            if exc.errno == errno.ENOENT:
                return None
            raise CheckError("file_unsafe_or_unreadable", 2) from None
        try:
            info = os.fstat(file_fd)
            if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
                raise CheckError("file_not_regular_or_too_large", 2)
            chunks: list[bytes] = []
            total = 0
            while True:
                chunk = os.read(file_fd, min(65536, limit + 1 - total))
                if not chunk:
                    return b"".join(chunks)
                chunks.append(chunk)
                total += len(chunk)
                if total > limit:
                    raise CheckError("file_too_large", 2)
        finally:
            os.close(file_fd)
    finally:
        os.close(fd)


def check_bundle(skill_root: Path) -> tuple[list[dict], bool]:
    checks: list[dict] = []
    ok = True
    root_fd = open_directory_fd(str(skill_root.absolute()))
    try:
        skill_md = read_regular_optional(root_fd, "SKILL.md")
        if skill_md is None or not skill_md.startswith(b"---\n"):
            checks.append({"name": "bundle:SKILL.md", "status": "missing"})
            ok = False
        else:
            checks.append({"name": "bundle:SKILL.md", "status": "present"})

        toon_raw = read_regular_optional(root_fd, "SKILL.toon")
        if toon_raw is None:
            checks.append({"name": "bundle:SKILL.toon", "status": "missing"})
            ok = False
        elif len(toon_raw) > MAX_TOON_BYTES:
            checks.append({"name": "bundle:SKILL.toon", "status": "oversized", "bytes": len(toon_raw)})
            ok = False
        else:
            checks.append({"name": "bundle:SKILL.toon", "status": "present", "bytes": len(toon_raw)})

        evals_raw = read_regular_optional(root_fd, "evals/evals.json")
        if evals_raw is None:
            checks.append({"name": "bundle:evals/evals.json", "status": "missing"})
            ok = False
        else:
            try:
                evals_data = json.loads(evals_raw.decode("utf-8"))
                count = len(evals_data.get("evals", [])) if isinstance(evals_data, dict) else 0
                status = "present" if count >= 4 else "incomplete"
                if status != "present":
                    ok = False
                checks.append({"name": "bundle:evals/evals.json", "status": status, "count": count})
            except (ValueError, UnicodeError):
                checks.append({"name": "bundle:evals/evals.json", "status": "invalid"})
                ok = False

        for ref_name in REQUIRED_REFERENCES:
            rel = f"references/{ref_name}"
            raw = read_regular_optional(root_fd, rel)
            present = raw is not None and len(raw.strip()) > 0
            checks.append({"name": f"bundle:{rel}", "status": "present" if present else "missing"})
            if not present:
                ok = False
    finally:
        os.close(root_fd)
    return checks, ok


def detect_json_token_categories(data: object) -> set[str]:
    found: set[str] = set()
    if isinstance(data, dict):
        for key, value in data.items():
            norm = str(key).lower().replace("-", "").replace("_", "")
            if norm in JSON_TOKEN_KEYS:
                found.add(JSON_TOKEN_KEYS[norm])
            if isinstance(value, dict) and norm in ("tokens", "design", "theme", "global", "semantic"):
                found.update(detect_json_token_categories(value))
    return found


def check_project(project_dir: str) -> tuple[list[dict], bool]:
    checks: list[dict] = []
    root_fd = open_directory_fd(project_dir)
    try:
        # 1. DESIGN.md check
        design_files: list[str] = []
        design_sections: set[str] = set()
        design_texts: list[str] = []
        for rel in DESIGN_MD_CANDIDATES:
            raw = read_regular_optional(root_fd, rel)
            if raw is None:
                continue
            text = raw.decode("utf-8", errors="replace")
            design_files.append(rel)
            design_texts.append(text)
            for section, pattern in DESIGN_MD_SECTION_PATTERNS.items():
                if pattern.search(text):
                    design_sections.add(section)
        design_status = "present" if design_files else "missing"
        checks.append({
            "name": "project:design_md",
            "status": design_status,
            "files": design_files,
            "sections_found": sorted(design_sections),
        })

        # 2. CSS / JSON / Tailwind Design Tokens check
        token_files: list[str] = []
        token_categories: set[str] = set()
        style_texts: list[str] = []
        for rel in TOKEN_FILE_CANDIDATES:
            raw = read_regular_optional(root_fd, rel, allow_design_token_file=True)
            if raw is None:
                continue
            text = raw.decode("utf-8", errors="replace")
            if rel.endswith(".json"):
                try:
                    parsed = json.loads(text)
                except ValueError:
                    continue
                cats = detect_json_token_categories(parsed)
                if cats:
                    token_files.append(rel)
                    token_categories.update(cats)
            elif rel.endswith(".css"):
                style_texts.append(text)
                css_cats = {m.group(1).lower() for m in CSS_TOKEN_RE.finditer(text)}
                if "@theme" in text:
                    css_cats.add("theme")
                if css_cats:
                    token_files.append(rel)
                    token_categories.update(css_cats)
            else:
                style_texts.append(text)
                if "theme" in text and ("extend" in text or "screens" in text or "colors" in text or "spacing" in text):
                    token_files.append(rel)
                    if "screens" in text:
                        token_categories.add("breakpoint")
                    if "colors" in text:
                        token_categories.add("color")
                    if "spacing" in text:
                        token_categories.add("space")
        tokens_status = "present" if token_files else "missing"
        checks.append({
            "name": "project:design_tokens",
            "status": tokens_status,
            "files": token_files,
            "categories_found": sorted(token_categories),
        })

        # 3. Responsive viewport & breakpoint configuration check
        viewport_files: list[str] = []
        has_viewport_meta = False
        has_responsive_rules = False
        for rel in VIEWPORT_FILE_CANDIDATES:
            raw = read_regular_optional(root_fd, rel)
            if raw is None:
                continue
            text = raw.decode("utf-8", errors="replace")
            if VIEWPORT_META_RE.search(text):
                has_viewport_meta = True
                viewport_files.append(rel)
            if RESPONSIVE_RULE_RE.search(text):
                has_responsive_rules = True
                if rel not in viewport_files:
                    viewport_files.append(rel)
        for text in style_texts + design_texts:
            if RESPONSIVE_RULE_RE.search(text):
                has_responsive_rules = True
                break
        if has_viewport_meta and has_responsive_rules:
            vp_status = "present"
        elif has_viewport_meta or has_responsive_rules:
            vp_status = "partial"
        else:
            vp_status = "missing"
        checks.append({
            "name": "project:responsive_viewport",
            "status": vp_status,
            "files": viewport_files,
            "has_viewport_meta": has_viewport_meta,
            "has_responsive_rules": has_responsive_rules,
        })

        ready = (
            design_status == "present"
            and tokens_status == "present"
            and vp_status == "present"
        )
        return checks, ready
    finally:
        os.close(root_fd)


def emit(payload: dict, as_json: bool) -> None:
    try:
        if as_json:
            print(json.dumps(payload, sort_keys=True))
        else:
            print(f'{payload["status"]}: offline web-design preflight; runtime_verified=false')
            for check in payload["checks"]:
                print(f'{check["name"]}: {check["status"]}')
            for warning in payload.get("warnings", []):
                print(f"warning: {warning}")
        sys.stdout.flush()
    except OSError:
        raise OutputError from None


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    as_json = "--json" in argv
    result: dict = {
        "skill": "web-design",
        "scope": "offline-web-design-preflight",
        "status": "error",
        "runtime_verified": False,
        "project_checked": False,
        "project_ready": False,
        "checks": [],
        "warnings": [],
    }
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument(
        "--project",
        help="explicit absolute nonsymlink project directory to inspect read-only",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="emit a structured JSON report without local path values",
    )
    try:
        args = parser.parse_args(argv)
        skill_root = Path(__file__).absolute().parent.parent
        bundle_checks, bundle_ok = check_bundle(skill_root)
        result["checks"].extend(bundle_checks)

        for tool in DISCOVERED_TOOLS:
            present = shutil.which(tool) is not None
            result["checks"].append({"name": f"tool:{tool}", "status": "present" if present else "missing"})
        result["warnings"].append("Tool discovery is not a version, installation, service, or runtime test.")

        exit_code = 0 if bundle_ok else 1
        if args.project is not None:
            proj_checks, proj_ready = check_project(args.project)
            result["checks"].extend(proj_checks)
            result["project_checked"] = True
            result["project_ready"] = proj_ready
            result["warnings"].append(
                "Project checks are read-only static inspections; no dev server, browser, or build was executed."
            )
            if bundle_ok and proj_ready:
                result["status"] = "ok"
            elif bundle_ok and not proj_ready:
                result["status"] = "needs_spec"
                exit_code = 1
            else:
                result["status"] = "blocked"
                exit_code = 1
        else:
            result["warnings"].append("No project directory supplied; only skill bundle integrity and tool discovery ran.")
            result["status"] = "ok" if bundle_ok else "blocked"

        emit(result, as_json)
        return exit_code
    except CheckError as exc:
        result["status"] = "blocked" if exc.exit_code == 1 else "error"
        result["checks"].append({"name": "input", "status": "blocked", "code": exc.code})
        emit(result, as_json)
        return exc.exit_code
    except OSError:
        result["checks"].append({"name": "filesystem", "status": "blocked", "code": "filesystem_unavailable"})
        emit(result, as_json)
        return 2


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except OutputError:
        os._exit(2)
