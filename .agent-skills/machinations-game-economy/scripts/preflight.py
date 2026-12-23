#!/usr/bin/env python3
"""Offline web-platform manifest check for machinations-game-economy; zero network calls."""
from __future__ import annotations

import argparse
import errno
import json
import os
from pathlib import Path
import re
import shutil
import stat
import sys

MAX_MANIFEST_BYTES = 128 * 1024
COMMAND = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.+-]{0,63}\Z")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}\Z")


class CheckError(Exception):
    def __init__(self, code: str, exit_code: int = 2):
        self.code, self.exit_code = code, exit_code


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise CheckError("invalid_arguments")


def directory_fd(absolute: Path) -> int:
    if not absolute.is_absolute() or ".." in absolute.parts:
        raise CheckError("absolute_nonsymlink_root_required")
    if not hasattr(os, "O_NOFOLLOW") or os.open not in os.supports_dir_fd:
        raise CheckError("secure_posix_traversal_unavailable")
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    fd = os.open(absolute.anchor, flags)
    try:
        for part in absolute.parts[1:]:
            child = os.open(part, flags, dir_fd=fd)
            os.close(fd)
            fd = child
        return fd
    except OSError as exc:
        os.close(fd)
        if exc.errno == errno.ENOENT:
            raise CheckError("source_root_missing", 1) from None
        raise CheckError("source_root_unsafe_or_unreadable") from None


def read_manifest_bytes(root_fd: int) -> bytes:
    dir_fd = os.open("references", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=root_fd)
    try:
        file_fd = os.open("source.json", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=dir_fd)
        try:
            info = os.fstat(file_fd)
            if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_MANIFEST_BYTES:
                raise CheckError("manifest_not_regular_or_too_large")
            chunks, total = [], 0
            while True:
                chunk = os.read(file_fd, min(65536, MAX_MANIFEST_BYTES + 1 - total))
                if not chunk:
                    return b"".join(chunks)
                chunks.append(chunk)
                total += len(chunk)
                if total > MAX_MANIFEST_BYTES:
                    raise CheckError("manifest_too_large")
        finally:
            os.close(file_fd)
    except OSError as exc:
        code = "manifest_missing" if exc.errno == errno.ENOENT else "manifest_unsafe_or_unreadable"
        raise CheckError(code, 1 if exc.errno == errno.ENOENT else 2) from None
    finally:
        os.close(dir_fd)


def load_manifest() -> dict:
    root = Path(__file__).absolute().parent.parent
    root_fd = directory_fd(root)
    try:
        raw = read_manifest_bytes(root_fd)
    finally:
        os.close(root_fd)
    try:
        data = json.loads(raw)
    except (ValueError, UnicodeError):
        raise CheckError("invalid_source_manifest") from None
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise CheckError("invalid_source_manifest")
    if data.get("source_type") != "web-platform":
        raise CheckError("invalid_source_type")
    if data.get("skill") != root.name:
        raise CheckError("manifest_skill_mismatch")
    if data.get("license") != "Proprietary":
        raise CheckError("unexpected_license_boundary")
    if "repository" in data or "commit" in data:
        raise CheckError("unexpected_github_pin_fields")
    for key in ("entry_url", "docs_url", "terms_url"):
        val = data.get(key)
        if not isinstance(val, str) or not val.startswith("https://machinations.io/"):
            raise CheckError("invalid_platform_url")
    if data.get("mcp_endpoint") != "https://my.machinations.io/mcp":
        raise CheckError("invalid_mcp_endpoint")
    for key in ("terms_effective_date", "audited_at"):
        val = data.get(key)
        if not isinstance(val, str) or not DATE.fullmatch(val):
            raise CheckError("invalid_audit_date")
    if not isinstance(data.get("public_pages"), list) or not data["public_pages"]:
        raise CheckError("missing_public_pages")
    if not isinstance(data.get("selected_models"), list) or not data["selected_models"]:
        raise CheckError("missing_selected_models")
    tools = data.get("tools", [])
    if not isinstance(tools, list) or len(tools) > 16:
        raise CheckError("invalid_tool_inventory")
    for tool in tools:
        if not isinstance(tool, dict) or not isinstance(tool.get("name"), str) or not COMMAND.fullmatch(tool["name"]):
            raise CheckError("invalid_tool_name")
    return data


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    result = {
        "scope": "offline-web-platform",
        "status": "error",
        "runtime_verified": False,
        "source_checked": False,
        "tool_versions_verified": False,
        "checks": [],
        "warnings": [],
    }
    as_json = "--json" in argv
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--json", action="store_true", help="emit structured JSON output")
    try:
        parser.parse_args(argv)
        data = load_manifest()
        result.update(
            skill=data["skill"],
            platform=data["platform"],
            entry_url=data["entry_url"],
            mcp_endpoint=data["mcp_endpoint"],
            license=data["license"],
            terms_effective_date=data["terms_effective_date"],
            selected_model_count=len(data["selected_models"]),
            public_page_count=len(data["public_pages"]),
        )
        result["checks"].append({"name": "manifest:web-platform", "status": "ok"})
        for tool in data.get("tools", []):
            present = shutil.which(tool["name"]) is not None
            result["checks"].append({"name": "tool:" + tool["name"], "status": "present" if present else "missing"})
        result["warnings"].append("Offline check only: no HTTP calls, OAuth login, or Credit usage performed.")
        result["warnings"].append("Community (free) plan diagrams are public and CC0-1.0 under Terms §9; use Starter/Pro for private models.")
        result["status"] = "ok"
        exit_code = 0
    except CheckError as exc:
        result["status"] = "blocked" if exc.exit_code == 1 else "error"
        result["checks"].append({"name": "input", "status": "blocked", "code": exc.code})
        exit_code = exc.exit_code
    except OSError:
        result["checks"].append({"name": "filesystem", "status": "blocked", "code": "filesystem_unavailable"})
        exit_code = 2

    if as_json:
        print(json.dumps(result, sort_keys=True))
    else:
        print(f'{result["status"]}: offline web-platform check only; runtime_verified=false')
        for check in result["checks"]:
            print(f'{check["name"]}: {check["status"]}')
        for warning in result["warnings"]:
            print(f"warning: {warning}")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
