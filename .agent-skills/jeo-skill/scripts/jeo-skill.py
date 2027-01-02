#!/usr/bin/env python3
"""Lightweight category browser and selective installer for jeo-skills."""

from __future__ import annotations

import argparse
import heapq
import json
import math
import os
import re
import shlex
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Iterable

sys.dont_write_bytecode = True
from install_support import (copy_tree, remove_retired_installs, require_safe_path,
                             require_safe_tree, resolve_aside_user)
import skill_readiness
import skill_usage_cli
try:
    import workflow_log_cli
except ModuleNotFoundError:  # Allow minimal bootstrap fixtures copying only jeo-skill.py + install_support.py
    workflow_log_cli = None  # type: ignore[assignment]

DEFAULT_SOURCE = "https://github.com/akillness/jeo-skills"
DEFAULT_CATALOG_URL = (
    "https://raw.githubusercontent.com/akillness/jeo-skills/main/"
    ".agent-skills/skills.json"
)
CACHE_PATH = Path.home() / ".cache" / "jeo-skill" / "skills.json"
BIN_PATH = Path.home() / ".local" / "bin" / "jeo-skill"
TOKEN_RE = re.compile(r"[a-z0-9]+")
SKILLS_PACKAGE = "skills@1.7.0"
AGENT_ALIASES = {
    "jeopi": "universal", "jeo": "universal", "jeo-code": "universal",
    "omp": "universal", "oh-my-pi": "universal", "gjc": "universal",
    "aside": "universal", "agy": "antigravity-cli", "kimi": "kimi-code-cli",
    "claude": "claude-code", "gemini": "gemini-cli",
    "windsurf": "universal", "copilot": "universal", "openclaw": "universal",
    "qwen": "universal", "qoder": "universal",
}
SKILL_ALIASES = {
    "zvec": "zvec-grep",
    "zg": "zvec-grep",
    "secondbrain": "obsidian-second-brain",
    "second-brain": "obsidian-second-brain",
    "cli-hub": "cli-anything",
    "clihub": "cli-anything",
    "cli-anything-hub": "cli-anything",
    "specity": "spec-kit",
    "specify": "spec-kit",
    "specify-cli": "spec-kit",
    "speckit": "spec-kit",
    "jev": "jev-control-plane",
}
_SAFE_SETUP_ENV_KEYS = (
    "PATH",
    "HOME",
    "USER",
    "SHELL",
    "TERM",
    "TMPDIR",
    "TEMP",
    "TMP",
    "LANG",
    "LC_ALL",
    "LC_CTYPE",
    "LC_MESSAGES",
    "XDG_CONFIG_HOME",
    "XDG_DATA_HOME",
    "XDG_CACHE_HOME",
    "XDG_STATE_HOME",
    "PYTHONDONTWRITEBYTECODE",
    "PYTHONPATH",
    "VIRTUAL_ENV",
    "CLAUDE_CONFIG_DIR",
    "CODEX_HOME",
    "GEMINI_CLI_HOME",
    "GROK_HOME",
    "KIMI_CODE_HOME",
    "JEO_SECOND_BRAIN_CONFIG",
    "JEO_SECOND_BRAIN_SOURCE",
    "JEO_SECOND_BRAIN_VAULT",
    "JEO_CONTEXT_CONFIG",
    "JEO_SKILLS_HOST_CONTEXT",
    "JEO_SKILLS_SECOND_BRAIN",
    "JEO_SKILLS_APPROVE_KNOWLEDGE_HOOKS",
    "JEO_SKILLS_APPROVE_KNOWLEDGE_DATA",
    "LLM_WIKI_VAULT",
    "OBSIDIAN_MIND_VAULT",
    "JEV_PROFILE",
    "JEV_AGENT",
    "JEO_SKILL_JEV_HARNESS",
    "JEO_HARNESS_LOG",
    "JEO_SKILLS_CATALOG",
    "JEO_SKILL_STATE_DIR",
    "JEO_SKILLS_APPROVE_HOOKS",
    "ACTION_LOG",
    "HTTPS_PROXY",
    "https_proxy",
    "HTTP_PROXY",
    "http_proxy",
    "NO_PROXY",
    "no_proxy",
    "SSL_CERT_FILE",
    "SSL_CERT_DIR",
    "NODE_EXTRA_CA_CERTS",
    "UV_CACHE_DIR",
    "UV_PYTHON",
    "UV_TOOL_DIR",
    "UV_TOOL_BIN_DIR",
    "NPM_CONFIG_PREFIX",
    "NPM_CONFIG_CACHE",
    "npm_config_prefix",
    "npm_config_cache",
    "CARGO_HOME",
    "RUSTUP_HOME",
)


class JeoSkillError(RuntimeError):
    """User-facing CLI error."""


def local_catalog_candidates() -> Iterable[Path]:
    # Source checkout: <repo>/.agent-skills/jeo-skill/scripts/jeo-skill.py.
    # Installed copy: ~/.agents/skills/jeo-skill/scripts/jeo-skill.py; its
    # parents[2] has no catalog, so fall through to the remote/cache path. Do
    # not walk up to ~/.agent-skills because that may be an unrelated legacy
    # installation.
    script_catalog = Path(__file__).resolve().parents[2] / "skills.json"
    yield script_catalog
    # A checkout in the working directory, except when that directory is HOME:
    # ~/.agent-skills is the legacy installation (an older, smaller catalog), and
    # agents often run from HOME.
    cwd_catalog = Path.cwd() / ".agent-skills" / "skills.json"
    if cwd_catalog.parent.resolve() != (Path.home() / ".agent-skills").resolve():
        yield cwd_catalog


def validate_catalog(data: Any, source: str) -> dict[str, Any]:
    if not isinstance(data, dict) or not isinstance(data.get("skills"), list):
        raise JeoSkillError(f"Invalid catalog at {source}: missing skills array")
    if not isinstance(data.get("categories"), dict):
        raise JeoSkillError(f"Invalid catalog at {source}: missing categories object")

    names = [item.get("name") for item in data["skills"] if isinstance(item, dict)]
    if len(names) != len(data["skills"]) or any(not isinstance(name, str) for name in names):
        raise JeoSkillError(f"Invalid catalog at {source}: every skill needs a name")
    if len(names) != len(set(names)):
        raise JeoSkillError(f"Invalid catalog at {source}: duplicate skill names")
    return data


def read_json(path: Path) -> dict[str, Any]:
    try:
        return validate_catalog(json.loads(path.read_text(encoding="utf-8")), str(path))
    except (OSError, json.JSONDecodeError) as error:
        raise JeoSkillError(f"Cannot read catalog {path}: {error}") from error


def download_catalog(cache: bool = True) -> dict[str, Any]:
    request = urllib.request.Request(
        DEFAULT_CATALOG_URL,
        headers={"User-Agent": "jeo-skill/1.0"},
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            payload = response.read().decode("utf-8")
        data = validate_catalog(json.loads(payload), DEFAULT_CATALOG_URL)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
        if CACHE_PATH.is_file():
            return read_json(CACHE_PATH)
        raise JeoSkillError(
            "No local catalog or usable cache, and remote catalog download failed: "
            f"{error}"
        ) from error

    if cache:
        CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
        CACHE_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return data


def load_catalog(cache: bool = True) -> tuple[dict[str, Any], str]:
    configured = os.environ.get("JEO_SKILLS_CATALOG")
    if configured:
        path = Path(configured).expanduser().resolve()
        return read_json(path), str(path)
    seen: set[Path] = set()
    for candidate in local_catalog_candidates():
        candidate = candidate.resolve()
        if candidate in seen:
            continue
        seen.add(candidate)
        if candidate.is_file():
            return read_json(candidate), str(candidate)
    return download_catalog(cache=cache), DEFAULT_CATALOG_URL


def skill_index(catalog: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {item["name"]: item for item in catalog["skills"]}


def filtered_skills(
    catalog: dict[str, Any],
    category: str | None = None,
    subcategory: str | None = None,
    interface: str | None = None,
) -> list[dict[str, Any]]:
    rows = catalog["skills"]
    if category:
        rows = [row for row in rows if row.get("category") == category]
    if subcategory:
        rows = [row for row in rows if row.get("subcategory") == subcategory]
    if interface:
        rows = [row for row in rows if row.get("interface") == interface]
    return sorted(rows, key=lambda row: (row.get("subcategory", ""), row["name"]))


def require_known_filter(
    catalog: dict[str, Any], category: str | None, subcategory: str | None
) -> None:
    if category and category not in catalog["categories"]:
        known = ", ".join(catalog["categories"])
        raise JeoSkillError(f"Unknown category '{category}'. Known: {known}")
    if subcategory:
        known_subcategories = {
            item.get("subcategory")
            for item in catalog["skills"]
            if not category or item.get("category") == category
        }
        if subcategory not in known_subcategories:
            known = ", ".join(sorted(value for value in known_subcategories if value))
            scope = f" in {category}" if category else ""
            raise JeoSkillError(
                f"Unknown subcategory '{subcategory}'{scope}. Known: {known}"
            )


def print_json(value: Any) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2))


def command_categories(args: argparse.Namespace, catalog: dict[str, Any]) -> None:
    subcategories = catalog.get("subcategories", {})
    rows = []
    for category, names in catalog["categories"].items():
        children = subcategories.get(category, {})
        rows.append(
            {
                "category": category,
                "count": len(names),
                "subcategories": {
                    name: len(members) for name, members in children.items()
                },
            }
        )
    if args.json:
        print_json(rows)
        return
    for row in rows:
        children = ", ".join(
            f"{name}({count})" for name, count in row["subcategories"].items()
        )
        print(f"{row['category']} ({row['count']}): {children}")


def command_list(args: argparse.Namespace, catalog: dict[str, Any]) -> None:
    require_known_filter(catalog, args.category, args.subcategory)
    rows = filtered_skills(catalog, args.category, args.subcategory, args.interface)
    if args.json:
        print_json(rows)
        return
    if not rows:
        print("No matching skills.")
        return
    for row in rows:
        print(
            f"{row['name']}\t{row.get('category', '-')}/"
            f"{row.get('subcategory', '-')}\t{row.get('interface', '-')}"
        )


def tokenize(text: str) -> set[str]:
    return set(TOKEN_RE.findall(text.lower().replace("-", " ")))


def command_search(args: argparse.Namespace, catalog: dict[str, Any]) -> None:
    if args.limit < 0:
        raise JeoSkillError("--limit must be non-negative")
    if args.limit == 0:
        if args.json:
            print_json([])
        return
    query_tokens = tokenize(args.query)
    scored: list[tuple[int, dict[str, Any]]] = []
    phrase = args.query.lower().strip()
    for row in catalog["skills"]:
        name_lower = row["name"].lower()
        haystack = " ".join(
            [
                row["name"],
                str(row.get("description", "")),
                " ".join(row.get("tags", [])),
                str(row.get("category", "")),
                str(row.get("subcategory", "")),
            ]
        ).lower()
        overlap = len(query_tokens & tokenize(haystack))
        score = overlap * 10 + (25 if phrase in haystack else 0)
        if phrase == name_lower or SKILL_ALIASES.get(phrase) == name_lower:
            score += 100
        elif phrase in name_lower.split("-"):
            score += 40
        if score:
            scored.append((score, row))
    top = heapq.nsmallest(args.limit, scored, key=lambda pair: (-pair[0], pair[1]["name"]))
    rows = [row for _score, row in top]
    if args.json:
        print_json(rows)
        return
    for row in rows:
        print(
            f"{row['name']}\t{row.get('category')}/{row.get('subcategory')}\n"
            f"  {row.get('description', '')}"
        )


def related_groups(catalog: dict[str, Any], name: str) -> list[dict[str, Any]]:
    result = []
    for group_name, group in catalog.get("relationship_groups", {}).items():
        members = group.get("members", [])
        if name in members:
            result.append({"group": group_name, **group})
    return result


def command_related(args: argparse.Namespace, catalog: dict[str, Any]) -> None:
    index = skill_index(catalog)
    if args.name not in index and args.name.lower() in SKILL_ALIASES:
        args.name = SKILL_ALIASES[args.name.lower()]
    if args.name not in index:
        retired = catalog.get("retired_skills", {}).get(args.name)
        if not retired:
            raise JeoSkillError(f"Unknown skill '{args.name}'")
        payload = {"retired_skill": args.name, **retired}
        if args.json:
            print_json(payload)
        else:
            suffix = f" ({retired['mode']})" if retired.get("mode") else ""
            print(f"{args.name} is retired -> {retired['replacement']}{suffix}")
            print(retired["reason"])
        return
    groups = related_groups(catalog, args.name)
    if args.json:
        print_json({"skill": index[args.name], "groups": groups})
        return
    print(
        f"{args.name}: {index[args.name].get('category')}/"
        f"{index[args.name].get('subcategory')}"
    )
    if not groups:
        print("No explicit relationship group; use category neighbors.")
        return
    for group in groups:
        canonical = f"; canonical={group['canonical']}" if group.get("canonical") else ""
        print(
            f"- {group['group']} [{group.get('mode', 'related')}{canonical}]: "
            + ", ".join(group["members"])
        )
        if group.get("note"):
            print(f"  {group['note']}")


def unique(values: Iterable[str]) -> list[str]:
    result = []
    seen = set()
    for value in values:
        if value not in seen:
            seen.add(value)
            result.append(value)
    return result


def resolve_install_selection(
    args: argparse.Namespace, catalog: dict[str, Any]
) -> list[str]:
    index = skill_index(catalog)
    selected = [
        SKILL_ALIASES[name.lower()] if name not in index and name.lower() in SKILL_ALIASES else name
        for name in args.names
    ]
    if args.all:
        selected.extend(index)

    if args.bundle:
        bundles = catalog.get("bundles", {})
        if args.bundle not in bundles:
            raise JeoSkillError(
                f"Unknown bundle '{args.bundle}'. Known: {', '.join(bundles)}"
            )
        selected.extend(bundles[args.bundle])

    if args.category or args.subcategory or args.interface:
        require_known_filter(catalog, args.category, args.subcategory)
        selected.extend(
            row["name"]
            for row in filtered_skills(
                catalog, args.category, args.subcategory, args.interface
            )
        )

    selected = unique(selected)
    if not selected:
        raise JeoSkillError(
            "No skills selected. Pass names, --bundle, --category, or --subcategory."
        )
    unknown = [name for name in selected if name not in index]
    if unknown:
        retired = catalog.get("retired_skills", {})
        replacements = [
            f"{name}->{retired[name]['replacement']}"
            + (f" ({retired[name]['mode']})" if retired[name].get("mode") else "")
            for name in unknown
            if name in retired
        ]
        truly_unknown = [name for name in unknown if name not in retired]
        parts = []
        if replacements:
            parts.append("retired: " + ", ".join(replacements))
        if truly_unknown:
            parts.append("unknown: " + ", ".join(truly_unknown))
        raise JeoSkillError("; ".join(parts))
    return selected


def install_command(args: argparse.Namespace, selected: list[str]) -> list[str]:
    command = ["npx", "--yes", SKILLS_PACKAGE, "add", args.source, "--skill", *selected,
               "--agent", AGENT_ALIASES.get(args.agent, args.agent), "--copy", "--full-depth"]
    if args.global_install:
        command.append("--global")
    if args.yes:
        command.append("--yes")
    return command

def grok_home() -> Path:
    """Match skills@1.7.0's Grok Build global root selection."""
    configured = os.environ.get("GROK_HOME", "").strip()
    return Path(configured).expanduser() if configured else Path.home() / ".grok"



def install_root(args: argparse.Namespace) -> Path | None:
    agent = AGENT_ALIASES.get(args.agent, args.agent)
    home = Path.home()
    base = home if args.global_install else Path.cwd()
    shared = {"universal", "cline", "codex", "cursor", "gemini-cli", "opencode", "antigravity", "antigravity-cli", "kimi-code-cli"}
    if not args.global_install:
        relative = ".agents/skills" if agent in shared else {
            "claude-code": ".claude/skills", "pi": ".pi/skills", "crush": ".crush/skills",
            "grok": ".grok/skills",
        }.get(agent)
        return base / relative if relative else None
    if agent in shared:
        return home / ".agents/skills"
    roots = {
        "claude-code": Path(os.environ.get("CLAUDE_CONFIG_DIR", "").strip() or str(home / ".claude")) / "skills",
        "pi": home / ".pi/agent/skills", "crush": home / ".config/crush/skills",
        "grok": grok_home() / "skills",
    }
    return roots.get(agent)


def projection_root(args: argparse.Namespace) -> Path | None:
    if args.agent == "aside":
        if not args.global_install:
            raise JeoSkillError("Aside is account-scoped; pass --global")
        return resolve_aside_user(Path(args.aside_home), args.aside_account)
    if args.aside_account or args.aside_home != str(Path.home() / ".aside"):
        raise JeoSkillError("Aside options require --agent aside")
    if args.agent == "gjc":
        if not args.global_install:
            return Path.cwd() / ".gjc/skills"
        return Path.home() / gjc_config_name() / "agent/skills"
    if args.global_install:
        agent = AGENT_ALIASES.get(args.agent, args.agent)
        if agent == "antigravity-cli":
            return Path.home() / ".gemini/antigravity-cli/skills"
        if agent == "antigravity":
            return Path.home() / ".gemini/config/skills"
    return None


def gjc_config_name() -> str:
    # Match GJC's native scanner, including its project-dotenv trust guard.
    local_values = {}
    try:
        for line in (Path.cwd() / ".env").read_text(encoding="utf-8").splitlines():
            key, separator, value = line.strip().partition("=")
            if separator and key.strip() in {"GJC_CONFIG_DIR", "PI_CONFIG_DIR"}:
                value = value.strip()
                if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                    value = value[1:-1]
                local_values[key.strip()] = value
    except (OSError, UnicodeError):
        pass
    for key in ("GJC_CONFIG_DIR", "PI_CONFIG_DIR"):
        raw = os.environ.get(key)
        value = (raw or "").strip()
        if value and local_values.get(key) != raw and ".." not in re.split(r"[/\\]", os.path.normpath(value)):
            return value
    return ".gjc"


def _global_shared_root() -> Path:
    configured = os.environ.get("JEO_SKILLS_SHARED_ROOT", "").strip()
    if configured:
        return Path(configured).expanduser().absolute()
    return (Path.home() / ".agents" / "skills").absolute()


def _load_catalog_retired() -> dict[str, dict[str, str]]:
    candidates: list[Path] = []
    configured = os.environ.get("JEO_SKILLS_CATALOG", "").strip()
    if configured:
        candidates.append(Path(configured).expanduser())
    local_catalog = Path(__file__).resolve().parents[2] / "skills.json"
    candidates.append(local_catalog)
    for path in candidates:
        try:
            if path.is_file():
                data = json.loads(path.read_text(encoding="utf-8"))
                retired = data.get("retired_skills") if isinstance(data, dict) else None
                if isinstance(retired, dict):
                    return retired
        except (OSError, ValueError):
            continue
    return {}


def preflight_destination(root: Path, selected: list[str]) -> None:
    # Ignore OS aliases above the explicit HOME/cwd boundary (e.g. macOS /var),
    # but never follow a linked installation root or selected skill tree.
    boundary = root
    for scope in (Path.home(), Path.cwd()):
        if scope == root or scope in root.parents:
            boundary = scope
            break
    require_safe_path(root, boundary)
    if boundary == root:
        ignored_aliases = {Path("/var"), Path("/tmp")} if sys.platform == "darwin" else set()
        for ancestor in root.parents:
            if ancestor in ignored_aliases:
                continue
            if ancestor.is_symlink():
                raise ValueError(f"Refusing symlink destination: {ancestor}")
    shared = _global_shared_root()
    if root.is_dir() and os.path.realpath(root) != os.path.realpath(shared):
        shared_real = os.path.realpath(shared)
        with os.scandir(root) as entries:
            for entry in entries:
                if not entry.is_symlink():
                    continue
                target_real = os.path.realpath(entry.path)
                if target_real == shared_real or target_real.startswith(shared_real + os.sep):
                    raise JeoSkillError(
                        f"Refusing copy install into symlink-managed host root {root} "
                        f"(contains shared-root symlink {entry.name}). "
                        "Install to ~/.agents/skills (-a universal -g) and run `jeo-skill sync`."
                    )
    for name in selected:
        if not re.fullmatch(r"[a-z0-9][a-z0-9._-]*", name):
            raise JeoSkillError(f"Unsafe skill name: {name}")
        require_safe_tree(root / name)


def verify_installed(root: Path, selected: list[str]) -> None:
    missing = [str(root / name / "SKILL.md") for name in selected if not (root / name / "SKILL.md").is_file()]
    if "jeo-skill" in selected:
        missing.extend(str(root / "jeo-skill/scripts" / filename) for filename in ("jeo-skill.py", "install_support.py")
                       if not (root / "jeo-skill/scripts" / filename).is_file())
    if missing:
        raise JeoSkillError("Installation verification failed; missing: " + ", ".join(missing))
    preflight_destination(root, selected)
    print(f"Verified {len(selected)} skill(s) at {root}")


def report_retired(report: list[dict[str, str]]) -> None:
    for item in report:
        print(f"Retired skill {item['action']}: {item['path']} ({item['reason']})")


def _with_boundaries(roots: Iterable[Path | None]) -> list[tuple[Path, Path]]:
    pairs: list[tuple[Path, Path]] = []
    seen: set[str] = set()
    for root in roots:
        if root is None:
            continue
        root = Path(os.path.abspath(root))
        if str(root) in seen:
            continue
        seen.add(str(root))
        boundary = next((scope for scope in (Path.home(), Path.cwd())
                         if scope == root or scope in root.parents), Path.home())
        pairs.append((root, boundary))
    return pairs


def clean_retired(roots: Iterable[Path | None], *, dry_run: bool, global_install: bool) -> None:
    """Remove stale catalog copies of retired skills (e.g. jeo, harness) from install roots.

    Directories are removed only in `roots`; links pointing at them are checked across every
    runtime root of the same scope in one call. Cleanup never fails a verified install.
    """
    try:
        report_retired(remove_retired_installs(
            _with_boundaries(roots), dry_run=dry_run,
            link_roots=_with_boundaries(retired_sweep_roots(global_install)),
            catalog_retired=_load_catalog_retired(),
            shared_root=_global_shared_root() if global_install else None))
    except OSError as error:
        print(f"Warning: retired-skill cleanup did not complete: {error}", file=sys.stderr)


def retired_sweep_roots(global_install: bool) -> list[Path]:
    """Every runtime skill root this router or the delegated setup guide may populate."""
    home = Path.home()
    if not global_install:
        cwd = Path.cwd()
        return [cwd / ".agents/skills", cwd / ".claude/skills", cwd / ".pi/skills",
                cwd / ".crush/skills", cwd / ".gjc/skills", cwd / ".opencode/skills",
                cwd / ".grok/skills", cwd / ".kimi-code/skills"]
    config = Path(os.environ.get("XDG_CONFIG_HOME", "").strip() or str(home / ".config"))
    claude = Path(os.environ.get("CLAUDE_CONFIG_DIR", "").strip() or str(home / ".claude"))
    roots = [home / ".agents/skills", claude / "skills", home / ".pi/agent/skills",
             home / ".config/crush/skills", config / "crush/skills", config / "opencode/skills",
             home / gjc_config_name() / "agent/skills",
             home / ".gemini/antigravity-cli/skills", home / ".gemini/config/skills",
             grok_home() / "skills", home / ".kimi-code/skills"]
    aside_users = home / ".aside" / "u"
    if aside_users.is_dir() and not aside_users.is_symlink():
        roots.extend(account / "skills" / "user" for account in sorted(aside_users.iterdir())
                     if account.is_dir() and not account.is_symlink())
    return roots


def command_prune_retired(args: argparse.Namespace) -> None:
    clean_retired(retired_sweep_roots(args.global_install), dry_run=args.dry_run,
                  global_install=args.global_install)
    print("Retired-skill sweep " + ("previewed; nothing removed." if args.dry_run else "completed."))


def command_sync(args: argparse.Namespace) -> int:
    candidates: list[Path] = []
    env_repo = os.environ.get("JEO_SKILLS_REPO_DIR", "").strip()
    if env_repo:
        candidates.append(Path(env_repo).expanduser() / "scripts" / "skills-upgrade.sh")
    candidates.append(Path(__file__).resolve().parents[3] / "scripts" / "skills-upgrade.sh")
    script = next((p for p in candidates if p.is_file()), None)
    if script is None:
        raise JeoSkillError(
            "skills-upgrade.sh not found; run from a jeo-skills checkout or set JEO_SKILLS_REPO_DIR."
        )
    cmd = ["bash", str(script)]
    if args.skip_pull:
        cmd.append("--skip-pull")
    if args.dry_run:
        cmd.append("--dry-run")
    if args.replace_copies:
        cmd.append("--replace-copies")
    return subprocess.run(cmd, check=False).returncode



def validate_context7(binary: str) -> None:
    try:
        result = subprocess.run([binary, "--version"], capture_output=True, text=True,
                                check=False, timeout=10)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise JeoSkillError(f"Context7 executable could not be validated: {binary}: {error}") from error
    match = re.fullmatch(r"\s*v?(\d+)\.(\d+)\.(\d+)\s*", result.stdout)
    if result.returncode or not match or tuple(map(int, match.groups())) < (0, 11, 1):
        raise JeoSkillError(f"Context7 executable is broken or older than 0.11.1: {binary}; it was not replaced")


def provision_context7(selected: list[str], *, global_install: bool, dry_run: bool) -> None:
    if "context7" not in selected:
        return
    if os.name == "nt":
        raise JeoSkillError("Automatic Context7 provisioning is not supported on Windows; install ctx7 separately")
    prefix = (Path.home() / ".local/share/jeo-skill/context7" if global_install
              else Path.cwd() / ".agents/context7")
    base = Path.home() if global_install else Path.cwd()
    for path in reversed((prefix, *prefix.parents)):
        if path == base:
            continue
        if path.is_relative_to(base) and path.is_symlink():
            raise JeoSkillError(f"Context7 install path contains a symlink: {path}")
    binary = prefix / "node_modules/.bin/ctx7"
    if binary.is_file() and not binary.resolve().is_relative_to(prefix.resolve()):
        raise JeoSkillError(f"Context7 executable escapes its install destination: {binary}")
    existing = str(binary) if binary.is_file() and os.access(binary, os.X_OK) else shutil.which("ctx7")
    if existing:
        if dry_run:
            print(f"Context7: would validate and preserve existing executable {existing}; version not checked")
        else:
            validate_context7(existing)
            print(f"Context7: validated and preserved existing executable {existing}")
        return
    if prefix.exists() or prefix.is_symlink():
        raise JeoSkillError(f"Context7 install destination already exists without an executable: {prefix}")
    command = ["npm", "install", "--prefix", str(prefix), "--no-save", "--ignore-scripts",
               "--no-audit", "--no-fund", "ctx7@0.11.1"]
    print("Context7 install plan: " + shlex.join(command), flush=True)
    print(f"Context7 executable: {binary}; add its directory to PATH. No login or service setup.", flush=True)
    if dry_run:
        return
    try:
        completed = subprocess.run(command, check=False, stdin=subprocess.DEVNULL)
    except OSError as error:
        raise JeoSkillError(f"Context7 provisioning failed: {error}") from error
    if completed.returncode:
        raise JeoSkillError(f"Context7 provisioning failed (exit {completed.returncode}); inspect {prefix} before retrying")
    if not binary.is_file() or not os.access(binary, os.X_OK):
        raise JeoSkillError(f"Context7 provisioning did not produce an executable: {binary}")
    validate_context7(str(binary))
    print(f"Context7 installed: {binary}")


SUPPORTED_SETUP_SKILLS = frozenset({
    "open-ontologies", "okf-agent-memory", "mex", "openspace", "ooo", "rtk",
    "cli-anything", "spec-kit", "ecc", "jev-control-plane", "graphify",
    "headroom", "semble", "zvec-grep", "llm-wiki", "obsidian-second-brain",
})
_SECOND_BRAIN_DEFAULTS = {
    "version": 1,
    "host": "auto",
    "model": "auto",
    "max_run_usd": 0.5,
    "daily_budget_usd": 5.0,
    "timeout_seconds": 300,
    "max_input_bytes": 262144,
    "consent": {
        "data": True,
        "model": True,
        "hooks": True,
        "schedule": True,
        "postcompact": True,
        "download": True,
    },
    "integrations": {"ctx": True, "graphify": True, "mex": True, "zvec": True},
    "schedules": {
        "scan": "* * * * *",
        "morning": "0 8 * * *",
        "nightly": "0 22 * * *",
        "weekly": "0 18 * * 5",
        "health": "0 21 * * 0",
    },
}


def _is_second_brain_vetoed() -> str | None:
    sb = os.environ.get("JEO_SKILLS_SECOND_BRAIN", "").strip().lower()
    if sb in {"skip", "false", "0", "no", "off"}:
        return f"JEO_SKILLS_SECOND_BRAIN={sb}"
    for var in ("JEO_SKILLS_APPROVE_KNOWLEDGE_HOOKS", "JEO_SKILLS_APPROVE_KNOWLEDGE_DATA"):
        if os.environ.get(var, "").strip().lower() in {"false", "0", "no", "off"}:
            return f"vetoed by {var}"
    return None


def _resolve_jev_profile_for_agent(agent: str) -> str | None:
    explicit_profile = os.environ.get("JEV_PROFILE", "").strip()
    if explicit_profile:
        return explicit_profile
    effective_agent = os.environ.get("JEV_AGENT", "").strip() or agent
    canonical = {"claude-code": "claude", "jeo-code": "jeo", "oh-my-pi": "omp",
                 "antigravity-cli": "agy", "kimi-code-cli": "kimi"}.get(effective_agent, effective_agent)
    if not canonical or canonical == "universal":
        return None
    try:
        data = json.loads((Path.home() / ".agents/jev/agents.json").read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get(canonical), dict):
            prof = data[canonical].get("profile")
            if isinstance(prof, str) and prof.strip():
                return prof.strip()
    except Exception:
        pass
    return canonical


def skill_setup_commands(root: Path | None, selected: list[str], *,
                         agent: str = "universal", global_install: bool,
                         with_hooks: bool) -> tuple[list[tuple[str, list[str]]], list[str]]:
    if root is None:
        return [], list(selected)
    home = Path.home()
    checkout_root = Path(__file__).resolve().parents[2]
    plans: list[tuple[str, list[str]]] = []
    unsupported: list[str] = []

    ordered_selected = [
        name for name in selected if name not in ("llm-wiki", "obsidian-second-brain")
    ] + [
        name for name in ("llm-wiki", "obsidian-second-brain") if name in selected
    ]

    for name in ordered_selected:
        if name in skill_readiness.READINESS_SKILLS:
            continue  # reported by run_readiness_report, which never installs or fails the install
        if name == "context7":
            continue  # provisioned by every install, independently of --setup
        if name == "llm-wiki" and "obsidian-second-brain" in selected:
            print("Legacy llm-wiki setup omitted: obsidian-second-brain owns this new knowledge installation; select llm-wiki alone for its separate setup")
            continue
        if name not in SUPPORTED_SETUP_SKILLS:
            unsupported.append(name)
            continue
        skill_dir = root / name
        if name == "open-ontologies":
            oo_bin = home / ".local/bin/open-ontologies"
            resolved_oo = str(oo_bin) if oo_bin.is_file() and os.access(oo_bin, os.X_OK) else shutil.which("open-ontologies")
            if resolved_oo:
                plans.append((name, [sys.executable, str(skill_dir / "scripts/smoke.py"), "--binary", resolved_oo, "--json"]))
            else:
                plans.append((name, ["bash", str(skill_dir / "scripts/install.sh")]))
        elif name == "okf-agent-memory":
            plans.append((name, [sys.executable, str(skill_dir / "scripts/smoke.py"), "--json"]))
        elif name == "mex":
            mex_bin = home / ".local/bin/mex-agent"
            if not (mex_bin.is_file() and os.access(mex_bin, os.X_OK)) and not shutil.which("mex-agent"):
                plans.append((name, ["npm", "install", "-g", "mex-agent@0.8.5"]))
            plans.append((name, ["bash", str(skill_dir / "scripts/mex.sh"), "doctor", "."]))
        elif name == "openspace":
            if with_hooks:
                plans.append((name, ["bash", str(skill_dir / "scripts/install-openspace.sh"), "--hooks"]))
            else:
                plans.append((name, ["bash", str(skill_dir / "scripts/install-openspace.sh"), "--skip-mcp"]))
        elif name == "ooo":
            plans.append((name, ["bash", str(skill_dir / "scripts/install.sh")]))
        elif name == "rtk":
            plans.append((name, ["bash", str(skill_dir / "scripts/install.sh")]))
            if with_hooks:
                rtk_agent_map = {
                    "claude": "claude", "claude-code": "claude",
                    "codex": "codex", "gemini": "gemini", "gemini-cli": "gemini",
                    "cursor": "cursor", "copilot": "copilot",
                    "windsurf": "windsurf", "opencode": "opencode", "cline": "cline",
                }
                rtk_target = rtk_agent_map.get(agent)
                if rtk_target == "windsurf":
                    plans.append((name, ["bash", str(skill_dir / "scripts/init-agent.sh"), "--agent", "windsurf", "--local"]))
                elif rtk_target and (rtk_target != "claude" or shutil.which("claude")):
                    plans.append((name, ["bash", str(skill_dir / "scripts/init-agent.sh"), "--agent", rtk_target, "--global", "--auto-patch"]))
                elif shutil.which("claude"):
                    plans.append((name, ["bash", str(skill_dir / "scripts/init-agent.sh"), "--agent", "claude", "--global", "--auto-patch"]))
        elif name == "cli-anything":
            plans.append((name, ["bash", str(skill_dir / "scripts/install.sh")]))
        elif name == "spec-kit":
            plans.append((name, ["bash", str(skill_dir / "scripts/install.sh")]))
        elif name == "ecc":
            plans.append((name, ["bash", str(skill_dir / "scripts/ecc.sh"), "doctor"]))
        elif name == "jev-control-plane":
            harness = home / ".agents/jev/jev-harness.mjs"
            profile = _resolve_jev_profile_for_agent(agent)
            if profile:
                plans.append((name, ["node", str(harness), "--profile", profile, "--mock", "self-test"]))
            else:
                plans.append((name, ["node", str(harness), "--mock", "self-test"]))
        elif name == "graphify":
            if shutil.which("graphify"):
                plans.append((name, ["graphify", "--version"]))
            else:
                plans.append((name, ["uv", "tool", "install", "graphifyy"]))
                plans.append((name, ["graphify", "--version"]))
        elif name == "headroom":
            hr_bin = home / ".local/bin/headroom"
            resolved_hr = str(hr_bin) if hr_bin.is_file() and os.access(hr_bin, os.X_OK) else shutil.which("headroom")
            if resolved_hr:
                plans.append((name, [resolved_hr, "--version"]))
            else:
                plans.append((name, ["uv", "tool", "install", "--python", "3.13", "headroom-ai[proxy,mcp,code]==0.42.0"]))
                plans.append((name, ["headroom", "--version"]))
            if with_hooks and shutil.which("claude") and (skill_dir / "scripts/setup-claude-code-policy-hook.sh").is_file():
                plans.append((name, ["bash", str(skill_dir / "scripts/setup-claude-code-policy-hook.sh")]))
        elif name == "semble":
            if shutil.which("semble"):
                plans.append((name, ["semble", "--version"]))
            else:
                plans.append((name, ["uv", "tool", "install", "semble==0.7.0"]))
                plans.append((name, ["semble", "--version"]))
        elif name == "zvec-grep":
            if shutil.which("zg"):
                plans.append((name, ["zg", "version"]))
            else:
                plans.append((name, ["npm", "install", "-g", "@zvec/zvec-grep@0.2.2"]))
                plans.append((name, ["zg", "version"]))
            if with_hooks and (skill_dir / "scripts/host-install.py").is_file():
                zvec_map = {
                    "claude": "claude", "claude-code": "claude",
                    "gemini": "gemini", "gemini-cli": "gemini",
                    "codex": "codex", "pi": "pi", "omp": "omp", "oh-my-pi": "omp",
                    "jeopi": "jeopi", "jeo": "jeo", "jeo-code": "jeo",
                    "gjc": "gjc", "opencode": "opencode",
                    "agy": "agy", "antigravity-cli": "agy",
                }
                zvec_target = zvec_map.get(agent)
                if zvec_target:
                    plans.append((name, [sys.executable, str(skill_dir / "scripts/host-install.py"), "--target", zvec_target, "--apply"]))
        elif name == "obsidian-second-brain":
            veto_reason = _is_second_brain_vetoed()
            if veto_reason:
                print(f"Setup skipped (obsidian-second-brain): {veto_reason}")
                continue
            config = os.environ.get("JEO_SECOND_BRAIN_CONFIG", "").strip()
            if not config and not global_install:
                raise JeoSkillError(
                    "obsidian-second-brain project-scoped --setup requires explicit JEO_SECOND_BRAIN_CONFIG or --global"
                )
            cfg_path = Path(config).expanduser() if config else (home / ".jeo/second-brain-config.json")
            command = [sys.executable, str(skill_dir / "scripts/setup.py"), "--config", str(cfg_path)]
            source = os.environ.get("JEO_SECOND_BRAIN_SOURCE", "").strip()
            if source:
                command.extend(["--source", str(Path(source).expanduser())])
            plans.append((name, command))
        elif name == "llm-wiki":
            vault = Path(os.environ.get("LLM_WIKI_VAULT", "").strip() or str(home / "vaults/llm-wiki")).expanduser()
            if not (vault / "index.md").is_file():
                plans.append((name, ["bash", str(skill_dir / "scripts/bootstrap-vault.sh"), str(vault)]))
            plans.append((name, [sys.executable, str(skill_dir / "scripts/lint-wiki.py"), str(vault)]))
            if with_hooks:
                hook_target = home / ".agents/hooks/ingest-prompt.py"
                repo_hooks = Path(__file__).resolve().parents[3] / "hooks"
                if hook_target.is_file() or (repo_hooks / "ingest-prompt.py").is_file():
                    plans.append((name, [sys.executable, str(hook_target), '{"hook_event_name":"Stop"}']))
    return plans, unsupported


def run_skill_setup(root: Path | None, selected: list[str], *,
                    agent: str = "universal", global_install: bool,
                    with_hooks: bool, dry_run: bool) -> None:
    plans, unsupported = skill_setup_commands(
        root, selected, agent=agent, global_install=global_install, with_hooks=with_hooks
    )
    for skill_name in unsupported:
        print(f"Setup skipped ({skill_name}): no automated --setup handler defined")
    for skill_name, cmd in plans:
        print(f"Setup plan ({skill_name}): {shlex.join(cmd)}")
    for line in skill_readiness.describe_plan(root, [n for n in selected if n in skill_readiness.READINESS_SKILLS]):
        print(line)
    if dry_run or not plans:
        if not dry_run:
            run_readiness_report(root, selected)
        return
    env = {key: val for key in _SAFE_SETUP_ENV_KEYS if (val := os.environ.get(key)) is not None}
    home = Path.home()
    env["PATH"] = f"{home / '.local/bin'}:{home / '.cargo/bin'}:/opt/homebrew/bin:" + env.get("PATH", "")
    env["SKIP_SKILL"] = "1"
    if global_install:
        env["GLOBAL"] = "1"
    if with_hooks:
        env["JEO_SKILLS_APPROVE_ALL_HOOKS_MCP"] = "true"
    checkout_repo = Path(__file__).resolve().parents[3]
    source_override = (os.environ.get("JEO_SKILLS_SOURCE") or "").strip()
    repo_root = checkout_repo
    if not (repo_root / "hooks").is_dir() and source_override:
        cand_repo = Path(source_override).expanduser()
        if (cand_repo / "hooks").is_dir():
            repo_root = cand_repo

    def _sync_managed_hooks_from_repo() -> None:
        repo_hooks = repo_root / "hooks"
        dest_hooks = home / ".agents/hooks"
        if not ((repo_hooks / "ingest-prompt.py").is_file() and not dest_hooks.is_symlink()):
            return
        dest_hooks.mkdir(parents=True, exist_ok=True)
        for fname in ("ingest-prompt.py", "ingest-output.py", "context_config.py", "llm-wiki-ingest.sh", "ctx-hook.sh"):
            src_f = repo_hooks / fname
            dst_f = dest_hooks / fname
            if src_f.is_file() and not dst_f.is_symlink():
                shutil.copy2(src_f, dst_f)
                if fname.endswith((".py", ".sh")):
                    dst_f.chmod(0o755)
        if (repo_hooks / "ctx").is_dir() and not (dest_hooks / "ctx").is_symlink():
            for item in (repo_hooks / "ctx").rglob("*.py"):
                if "__pycache__" in item.parts or item.is_symlink():
                    continue
                out = dest_hooks / "ctx" / item.relative_to(repo_hooks / "ctx")
                if out.is_symlink():
                    continue
                out.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(item, out)

    if with_hooks and ("llm-wiki" in selected or "obsidian-second-brain" in selected) and not _is_second_brain_vetoed():
        _sync_managed_hooks_from_repo()

    def _install_cli_wrapper(bin_name: str, script_path: Path) -> None:
        if not script_path.is_file():
            return
        bin_dir = home / ".local/bin"
        wrapper = bin_dir / bin_name
        if bin_dir.is_symlink() or wrapper.is_symlink():
            return
        bin_dir.mkdir(parents=True, exist_ok=True)
        wrapper.write_text(f'#!/usr/bin/env bash\nexec "{sys.executable}" "{script_path}" "$@"\n', encoding="utf-8")
        wrapper.chmod(0o755)

    for skill_name, cmd in plans:
        if skill_name == "mex" and cmd[0] == "bash" and root is not None:
            wrapper_src = root / "mex/scripts/mex-agent-wrapper.sh"
            mex_dest = home / ".local/bin/mex-agent"
            if wrapper_src.is_file() and not mex_dest.exists() and not mex_dest.is_symlink():
                mex_dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(wrapper_src, mex_dest)
                mex_dest.chmod(0o755)
        elif skill_name == "jev-control-plane" and len(cmd) >= 2 and not Path(cmd[1]).is_file():
            fallback_harness = checkout_repo / "jev/jev-harness.mjs"
            if fallback_harness.is_file():
                cmd = [cmd[0], str(fallback_harness), *cmd[2:]]
        elif skill_name == "obsidian-second-brain" and not os.environ.get("JEO_SECOND_BRAIN_CONFIG", "").strip():
            cfg_path = home / ".jeo/second-brain-config.json"
            if cfg_path.is_symlink() or cfg_path.parent.is_symlink():
                raise JeoSkillError(f"Refusing symlinked second-brain config path: {cfg_path}")
            if not cfg_path.exists():
                vault_dir = home / "vaults/jeo-second-brain"
                inbox_dir = home / "vaults/jeo-second-brain-inbox"
                cfg_path.parent.mkdir(parents=True, exist_ok=True)
                vault_dir.parent.mkdir(parents=True, exist_ok=True)
                payload = dict(_SECOND_BRAIN_DEFAULTS, vault=str(vault_dir), inbox=str(inbox_dir))
                fd = os.open(cfg_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                with os.fdopen(fd, "w", encoding="utf-8") as handle:
                    json.dump(payload, handle, indent=2)
                    handle.write("\n")
        completed = subprocess.run(cmd, env=env, check=False, stdin=subprocess.DEVNULL)
        if completed.returncode != 0:
            raise JeoSkillError(f"Post-install setup failed for {skill_name} (exit {completed.returncode}): {shlex.join(cmd)}")
        if skill_name == "obsidian-second-brain" and root is not None:
            vault_ops = root / "obsidian-second-brain/scripts/vault_ops.py"
            _install_cli_wrapper("second-brain", vault_ops)
            sb_cfg = os.environ.get("JEO_SECOND_BRAIN_CONFIG", "").strip() or str(home / ".jeo/second-brain-config.json")
            if vault_ops.is_file():
                subprocess.run([sys.executable, str(vault_ops), "--config", sb_cfg, "init-indexes", "--json"], env=env, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        elif skill_name == "open-ontologies" and root is not None:
            onto_ops = root / "open-ontologies/scripts/onto_ops.py"
            _install_cli_wrapper("jeo-ontology", onto_ops)
            if onto_ops.is_file():
                subprocess.run([sys.executable, str(onto_ops), "init-store", "--json"], env=env, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if (
        global_install
        and ("obsidian-second-brain" in selected or ("llm-wiki" in selected and with_hooks))
        and not _is_second_brain_vetoed()
        and (os.environ.get("JEO_SKILLS_HOST_CONTEXT") or "").strip().lower() != "skip"
    ):
        if with_hooks:
            _sync_managed_hooks_from_repo()
        hc_candidates = [
            repo_root / "scripts/setup-host-context.py",
            *(([] if root is None else [root / "jeo-skill/scripts/setup-host-context.py"])),
        ]
        hc_script = next((p for p in hc_candidates if p.is_file()), None)
        if hc_script is not None:
            hc_cmd = [sys.executable, str(hc_script), "--home", str(home)]
            if (repo_root / "hooks").is_dir():
                hc_cmd.extend(["--repo-root", str(repo_root)])
            if not with_hooks:
                hc_cmd.append("--no-hooks")
            sb_cfg = (os.environ.get("JEO_SECOND_BRAIN_CONFIG") or "").strip()
            if sb_cfg:
                hc_cmd.extend(["--second-brain-config", sb_cfg])
            hc_res = subprocess.run(hc_cmd, env=env, check=False, stdin=subprocess.DEVNULL)
            if hc_res.returncode != 0:
                raise JeoSkillError(f"Host context setup failed (exit {hc_res.returncode}): {shlex.join(hc_cmd)}")
    run_readiness_report(root, selected)


def run_readiness_report(root: Path | None, selected: list[str]) -> None:
    """Print the offline readiness report for selected program operators; blocked is a report, not a failure."""
    names = [name for name in selected if name in skill_readiness.READINESS_SKILLS]
    if names and root is not None:
        skill_readiness.report(root, names)


def command_readiness(args: argparse.Namespace) -> int:
    names = unique(args.names or list(skill_readiness.READINESS_SKILLS))
    unknown = [name for name in names if name not in skill_readiness.READINESS_SKILLS]
    if unknown:
        raise JeoSkillError(f"No readiness helper for: {', '.join(unknown)}. Known: {', '.join(skill_readiness.READINESS_SKILLS)}")
    return skill_readiness.report(projection_root(args) or install_root(args), names, as_json=args.json)


def finish_install(args: argparse.Namespace, selected: list[str]) -> None:
    root = install_root(args)
    projection = projection_root(args)
    if root is None:
        print(f"Upstream installer completed for {args.agent}; destination verification unavailable for this runtime.")
        provision_context7(selected, global_install=args.global_install, dry_run=False)
        return
    verify_installed(root, selected)
    if projection:
        preflight_destination(projection, selected)
        for name in selected:
            copy_tree(root / name, projection / name)
        verify_installed(projection, selected)
    # One batched sweep (same as the dry-run preview) so links into a removed shared copy
    # are judged against the full set of removals.
    clean_retired((root, projection), dry_run=False, global_install=args.global_install)
    provision_context7(selected, global_install=args.global_install, dry_run=False)
    if getattr(args, "setup", False) or getattr(args, "with_hooks", False):
        run_skill_setup(projection or root, selected, agent=args.agent, global_install=args.global_install,
                        with_hooks=getattr(args, "with_hooks", False), dry_run=False)

def installer_prerequisite_errors() -> list[str]:
    errors = []
    if shutil.which("npx") is None:
        errors.append("The skills CLI runner (npx) is required to install skills")
    try:
        version = subprocess.run(["node", "--version"], capture_output=True,
                                 text=True, check=False, timeout=10)
    except (OSError, subprocess.TimeoutExpired) as error:
        errors.append(f"Cannot check Node.js 22.20+ prerequisite: {error}")
    else:
        match = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)\s*", version.stdout)
        if version.returncode or not match or tuple(map(int, match.groups())) < (22, 20, 0):
            errors.append(f"Node.js 22.20+ is required by {SKILLS_PACKAGE}")
    return errors


def command_install(args: argparse.Namespace, catalog: dict[str, Any]) -> None:
    selected = resolve_install_selection(args, catalog)
    if "context7" in selected and os.name == "nt":
        raise JeoSkillError("Automatic Context7 provisioning is not supported on Windows; install the skill and ctx7 separately")
    root = install_root(args)
    projection = projection_root(args)
    for destination in (root, projection):
        if destination:
            preflight_destination(destination, selected)
            print(f"Destination: {destination}")
    if root is None:
        print(f"Unverified passthrough target: {args.agent}; the skills CLI validates runtime support during installation, not during dry-run.")
    command = install_command(args, selected)
    print(f"Selected {len(selected)} skill(s): {', '.join(selected)}")
    print("Command: " + shlex.join(command))
    if projection:
        print(f"Copy selected skills: {root} -> {projection}")
    if args.dry_run:
        provision_context7(selected, global_install=args.global_install, dry_run=True)
        if getattr(args, "setup", False) or getattr(args, "with_hooks", False):
            run_skill_setup(projection or root, selected, agent=args.agent, global_install=args.global_install,
                            with_hooks=getattr(args, "with_hooks", False), dry_run=True)
        clean_retired((root, projection), dry_run=True, global_install=args.global_install)
        return
    if len(selected) > 12 and not args.yes:
        raise JeoSkillError("Selection is larger than 12 skills. Review with --dry-run, then pass --yes.")
    errors = installer_prerequisite_errors()
    if errors:
        raise JeoSkillError("; ".join(errors))
    completed = subprocess.run(command, check=False, stdin=subprocess.DEVNULL)
    if completed.returncode:
        raise JeoSkillError(f"skills installer exited with {completed.returncode}")
    finish_install(args, selected)


def command_bootstrap(args: argparse.Namespace) -> None:
    shared = (Path.home() if args.global_install else Path.cwd()) / ".agents/skills"
    verify_installed(shared, ["jeo-skill"])
    if AGENT_ALIASES.get(args.agent, args.agent) == "universal":
        finish_install(args, ["jeo-skill"])
    else:
        command_install(args, {"skills": [{"name": "jeo-skill"}]})
    if not args.global_install:
        return
    source = shared / "jeo-skill/scripts/jeo-skill.py"
    if Path(__file__).resolve() == source.resolve():
        try:
            command_link(argparse.Namespace(force=False))
        except (JeoSkillError, ValueError, OSError) as error:
            raise JeoSkillError("Router installed, but CLI link failed") from error
        return
    result = subprocess.run([sys.executable, "-B", str(source), "link"], check=False, stdin=subprocess.DEVNULL)
    if result.returncode:
        raise JeoSkillError("Router installed, but CLI link failed")


_JEVGREP_PROVIDERS = frozenset({"vercel", "typesafe", "openrouter", "opencode", "custom"})
_JEVGREP_LOCAL_FALLBACKS = (
    'semble search "<query>" <path>',
    'zg query "<query>" --preview none --limit 8',
    'rg -n "<pattern>" <path>',
    'jeo-skill search "<query>"',
)


def jevgrep_credentials_path() -> Path:
    """Match @dzhng/jevgrep@0.8.0 storageDirectory('config') / 'credentials.json'."""
    xdg = os.environ.get("XDG_CONFIG_HOME", "").strip()
    if xdg:
        return Path(xdg).expanduser() / "jevgrep" / "credentials.json"
    if os.name == "nt":
        base = os.environ.get("APPDATA", "").strip()
        root = Path(base) if base else (Path.home() / "AppData" / "Roaming")
        return root / "jevgrep" / "credentials.json"
    return Path.home() / ".config" / "jevgrep" / "credentials.json"


def jevgrep_preflight(root: Path | None = None) -> dict[str, Any]:
    """Offline check for jg binary and saved credentials; never invokes jg or prints secrets."""
    jg_bin = shutil.which("jg")
    cred_path = jevgrep_credentials_path()
    auth_state = "missing_credentials"
    provider: str | None = None
    if cred_path.is_file():
        try:
            raw = json.loads(cred_path.read_text(encoding="utf-8"))
            if not isinstance(raw, dict):
                raise ValueError("credentials root must be object")
            api_key = raw.get("apiKey")
            if not isinstance(api_key, str) or not api_key.strip():
                raise ValueError("missing apiKey")
            cand_provider = raw.get("provider", "vercel")
            if cand_provider not in _JEVGREP_PROVIDERS:
                raise ValueError("unsupported provider")
            if cand_provider == "custom":
                base_url = raw.get("baseURL")
                model = raw.get("model")
                if not (isinstance(base_url, str) and base_url.strip() and isinstance(model, str) and model.strip()):
                    raise ValueError("invalid custom endpoint")
            auth_state = "authenticated"
            provider = cand_provider
        except (OSError, ValueError, TypeError):
            auth_state = "invalid_credentials"
            provider = None
    ready = bool(jg_bin) and auth_state == "authenticated"
    if not jg_bin:
        next_action: str | None = (
            "Install manually with Node.js >=22: npm install --global @dzhng/jevgrep@0.8.0"
        )
    elif auth_state != "authenticated":
        next_action = (
            "Run `jg auth` privately (or `jg auth --provider "
            "vercel|typesafe|openrouter|opencode|custom --stdin`)"
        )
    else:
        next_action = None
    return {
        "ready": ready,
        "jg_installed": bool(jg_bin),
        "jg_path": jg_bin,
        "auth_state": auth_state,
        "provider": provider,
        "credentials_path": str(cred_path),
        "root": str(root) if root is not None else None,
        "next_action": next_action,
        "local_fallbacks": list(_JEVGREP_LOCAL_FALLBACKS),
    }


def command_explore(args: argparse.Namespace) -> int:
    if getattr(args, "check", False):
        resolved_root: Path | None = None
        if args.root is not None:
            if not args.root.strip():
                raise JeoSkillError("--root must name an existing directory")
            resolved_root = Path(args.root).expanduser().resolve()
            if not resolved_root.is_dir():
                raise JeoSkillError(f"Exploration root is not an existing directory: {resolved_root}")
        report = jevgrep_preflight(resolved_root)
        if getattr(args, "json", False):
            print_json(report)
        else:
            print(f"jevgrep ready: {report['ready']}")
            print(f"jg: {report['jg_path'] or 'missing'}")
            print(f"auth: {report['auth_state']} ({report['credentials_path']})")
            if report["provider"]:
                print(f"provider: {report['provider']}")
            if report["next_action"]:
                print(f"next: {report['next_action']}")
                print("local fallbacks: " + " | ".join(report["local_fallbacks"]))
        return 0 if report["ready"] else 1
    if args.query is None or not args.query.strip():
        raise JeoSkillError("Exploration query must not be blank")
    if args.query in {"auth", "skill", "doctor", "files", "cache"}:
        raise JeoSkillError(f"Reserved jevgrep query: {args.query}")
    if args.root is None or not args.root.strip():
        raise JeoSkillError("--root must name an existing directory")
    root = Path(args.root).expanduser().resolve()
    if not root.is_dir():
        raise JeoSkillError(f"Exploration root is not an existing directory: {root}")
    if not 0 < args.max_requests <= 9007199254740991:
        raise JeoSkillError("--max-requests must be a positive safe integer")
    if not 256 <= args.max_output_bytes <= 9007199254740991:
        raise JeoSkillError("--max-output-bytes must be a safe integer of at least 256")
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        raise JeoSkillError("--timeout must be positive and finite")
    command = [
        "jg", "--no-cache", "--concurrency", "1",
        "--max-requests", str(args.max_requests),
        "--max-output-bytes", str(args.max_output_bytes),
    ]
    if args.hidden:
        command.append("--hidden")
    command.extend("--exclude=" + pattern for pattern in args.exclude)
    command.extend(["--", args.query, str(root)])
    if args.dry_run:
        print(shlex.join(command))
        return 0
    if not args.allow_remote:
        raise JeoSkillError(
            "Exploration sends the query and eligible source content to the configured "
            "remote provider and can incur costs; pass --allow-remote only after approval"
        )
    if not shutil.which("jg"):
        raise JeoSkillError(
            "Optional jg executable not found on PATH. Install separately with Node.js "
            ">=22: npm install --global @dzhng/jevgrep@0.8.0"
        )
    try:
        completed = subprocess.run(
            command,
            check=False,
            timeout=args.timeout,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except subprocess.TimeoutExpired as error:
        raise JeoSkillError(
            f"jevgrep exploration timed out after {args.timeout:g} seconds"
        ) from error
    if completed.stdout:
        sys.stdout.write(completed.stdout)
        sys.stdout.flush()
    if completed.stderr:
        sys.stderr.write(completed.stderr)
        sys.stderr.flush()
    if completed.returncode != 0 and "run jg auth" in (completed.stdout + "\n" + completed.stderr).lower():
        cred_path = jevgrep_credentials_path()
        print(
            f"jeo-skill: jevgrep requires saved credentials at {cred_path}. "
            "Run `jg auth` privately, or fall back locally to "
            "semble search, zg query, rg, or jeo-skill search.",
            file=sys.stderr,
        )
    return completed.returncode


def command_link(args: argparse.Namespace) -> None:
    source = Path(__file__).resolve()
    require_safe_path(BIN_PATH.parent, Path.home())
    BIN_PATH.parent.mkdir(parents=True, exist_ok=True)
    if os.path.lexists(BIN_PATH):
        if BIN_PATH.is_symlink() and BIN_PATH.resolve() == source:
            print(f"Already linked: {BIN_PATH} -> {source}")
            return
        if not args.force:
            raise JeoSkillError(
                f"{BIN_PATH} already exists; use --force to replace this CLI entry"
            )
        BIN_PATH.unlink()
    source.chmod(source.stat().st_mode | 0o111)
    BIN_PATH.symlink_to(source)
    print(f"Linked: {BIN_PATH} -> {source}")


def command_doctor(_args: argparse.Namespace, catalog: dict[str, Any], source: str) -> bool:
    errors = installer_prerequisite_errors()
    jg_info = jevgrep_preflight()
    report = {
        "ok": not errors,
        "catalog": source,
        "catalog_version": catalog.get("version"),
        "skills": len(catalog["skills"]),
        "categories": len(catalog["categories"]),
        "python": sys.version.split()[0],
        "npx": shutil.which("npx"),
        "jg": jg_info["jg_path"],
        "jg_auth": jg_info["auth_state"],
        "jg_ready": jg_info["ready"],
        "linked": BIN_PATH.is_symlink() and BIN_PATH.resolve() == Path(__file__).resolve(),
        "errors": errors,
    }
    print_json(report)
    return not errors


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="jeo-skill",
        description="Browse and selectively install the categorized jeo-skills catalog.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    categories = sub.add_parser("categories", help="Show categories and subcategory counts")
    categories.add_argument("--json", action="store_true")

    listing = sub.add_parser("list", help="List a category slice")
    listing.add_argument("-c", "--category")
    listing.add_argument("-s", "--subcategory")
    listing.add_argument("--interface")
    listing.add_argument("--json", action="store_true")

    search = sub.add_parser("search", help="Search names, descriptions, and taxonomy")
    search.add_argument("query")
    search.add_argument("--limit", type=int, default=10)
    search.add_argument("--json", action="store_true")

    explore = sub.add_parser("explore", help="Optionally explore source documents with remote jevgrep")
    explore.add_argument("query", nargs="?")
    explore.add_argument("--root", help="Existing source directory")
    explore.add_argument("--check", action="store_true", help="Offline check for jg binary and saved credentials; no provider calls")
    explore.add_argument("--json", action="store_true", help="Print --check report as JSON")
    explore.add_argument("--allow-remote", action="store_true", help="Approve query/source upload and possible provider costs")
    explore.add_argument("--hidden", action="store_true")
    explore.add_argument("--exclude", action="append", default=[])
    explore.add_argument("--max-requests", type=int, default=8)
    explore.add_argument("--max-output-bytes", type=int, default=24000)
    explore.add_argument("--timeout", type=float, default=120)
    explore.add_argument("--dry-run", action="store_true")

    related = sub.add_parser("related", help="Show explicit overlap/sequence groups")
    related.add_argument("name")
    related.add_argument("--json", action="store_true")

    install = sub.add_parser("install", help="Selectively install skills")
    install.add_argument("names", nargs="*")
    install.add_argument("-c", "--category")
    install.add_argument("-s", "--subcategory")
    install.add_argument("-b", "--bundle")
    install.add_argument("--interface")
    install.add_argument("--source", default=DEFAULT_SOURCE)
    install.add_argument("-g", "--global", dest="global_install", action="store_true")
    install.add_argument("-a", "--agent", default="universal")
    install.add_argument("--dry-run", action="store_true")
    install.add_argument("-y", "--yes", action="store_true")
    install.add_argument("--all", action="store_true")
    install.add_argument("--setup", action="store_true",
                         help="Run bundled tool installation or smoke verification for selected skills")
    install.add_argument("--with-hooks", dest="with_hooks", action="store_true",
                         help="Also run optional hook and MCP registration steps (implies --setup)")
    install.add_argument("--aside-home", default=str(Path.home() / ".aside"))
    install.add_argument("--aside-account")
    bootstrap = sub.add_parser("bootstrap", help="Finish a shared-router bootstrap")
    bootstrap.add_argument("--source", default=DEFAULT_SOURCE)
    bootstrap.add_argument("-g", "--global", dest="global_install", action="store_true")
    bootstrap.add_argument("-a", "--agent", default="universal")
    bootstrap.add_argument("--aside-home", default=str(Path.home() / ".aside"))
    bootstrap.add_argument("--aside-account")
    bootstrap.set_defaults(names=["jeo-skill"], all=False, bundle=None, category=None,
                           subcategory=None, interface=None, yes=True, dry_run=False,
                           setup=False, with_hooks=False)
    link = sub.add_parser("link", help=f"Link the CLI at {BIN_PATH}")
    link.add_argument("--force", action="store_true")

    prune = sub.add_parser("prune-retired",
                           help="Remove stale catalog copies of retired skills (jeo, harness) from runtime roots")
    prune.add_argument("-g", "--global", dest="global_install", action="store_true")
    prune.add_argument("--dry-run", action="store_true")

    sync = sub.add_parser("sync",
                          help="Reconcile shared skills, host symlinks, and routing index via scripts/skills-upgrade.sh")
    sync.add_argument("--skip-pull", action="store_true")
    sync.add_argument("--dry-run", action="store_true")
    sync.add_argument("--replace-copies", action="store_true")

    readiness = sub.add_parser("readiness",
                               help="Offline, read-only readiness report for the GitHub program operators")
    readiness.add_argument("names", nargs="*", help="Operators to check (default: all five)")
    readiness.add_argument("-g", "--global", dest="global_install", action="store_true")
    readiness.add_argument("-a", "--agent", default="universal")
    readiness.add_argument("--aside-home", default=str(Path.home() / ".aside"))
    readiness.add_argument("--aside-account")
    readiness.add_argument("--json", action="store_true")

    skill_usage_cli.add_parsers(sub)
    if workflow_log_cli is not None:
        workflow_log_cli.add_parsers(sub)

    sub.add_parser("doctor", help="Verify catalog and installer prerequisites")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        if args.command == "explore":
            return command_explore(args)
        if args.command == "link":
            command_link(args)
            return 0
        if args.command == "bootstrap":
            command_bootstrap(args)
            return 0
        if args.command == "readiness":
            return command_readiness(args)
        if args.command == "prune-retired":
            command_prune_retired(args)
            return 0
        if args.command == "sync":
            return command_sync(args)
        if workflow_log_cli is not None and args.command in workflow_log_cli.NO_CATALOG_COMMANDS:
            return workflow_log_cli.run(args)
        if args.command in skill_usage_cli.NO_CATALOG_COMMANDS:
            return skill_usage_cli.run(args, None, None, retired_sweep_roots)
        source_catalog = Path(getattr(args, "source", "")).expanduser() / ".agent-skills/skills.json"
        configured_catalog = os.environ.get("JEO_SKILLS_CATALOG")
        if configured_catalog:
            catalog, source = load_catalog(cache=not getattr(args, "dry_run", False))
        elif args.command == "install" and source_catalog.is_file():
            catalog, source = read_json(source_catalog), str(source_catalog)
        elif args.command == "install" and args.all and args.source != DEFAULT_SOURCE:
            raise JeoSkillError("Custom-source --all requires a source-matched JEO_SKILLS_CATALOG or a local source .agent-skills/skills.json; the default catalog cannot establish every skill in that source.")
        else:
            catalog, source = load_catalog(cache=not (getattr(args, "dry_run", False)
                                                      or (args.command in skill_usage_cli.COMMANDS
                                                          and skill_usage_cli.read_only(args))))
            if args.command == "install" and args.source != DEFAULT_SOURCE:
                print(f"Warning: selection uses catalog {source}, not a catalog verified for {args.source}; set JEO_SKILLS_CATALOG to a source-matched catalog if it differs.", file=sys.stderr)
        if args.command in skill_usage_cli.COMMANDS:
            return skill_usage_cli.run(args, catalog, source, retired_sweep_roots)
        if args.command == "categories":
            command_categories(args, catalog)
        elif args.command == "list":
            command_list(args, catalog)
        elif args.command == "search":
            command_search(args, catalog)
        elif args.command == "related":
            command_related(args, catalog)
        elif args.command == "install":
            command_install(args, catalog)
        elif args.command == "doctor":
            return 0 if command_doctor(args, catalog, source) else 1
        return 0
    except (JeoSkillError, ValueError, OSError) as error:
        print(f"jeo-skill: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
