"""Canonical host skill-root registry shared by installer and link-refresh tools."""

from __future__ import annotations

import os
from pathlib import Path

SHARED_ROOT_ENV = "JEO_SKILLS_SHARED_ROOT"

DEFAULT_LINK_HOSTS: dict[str, Path] = {
    "claude": Path("~/.claude/skills"),
    "pi": Path("~/.pi/agent/skills"),
    "gjc": Path("~/.gjc/agent/skills"),
    "antigravity": Path("~/.gemini/antigravity-cli/skills"),
}

# Hosts that natively discover ~/.agents/skills; symlinking catalog skills into
# their host-specific skill directories duplicates every skill.
SHARED_ROOT_HOSTS: dict[str, Path] = {
    "opencode-config": Path("~/.config/opencode/skills"),
    "cursor": Path("~/.cursor/skills"),
    "jeo": Path("~/.jeo/skills"),
    "jeobts": Path("~/.jeobts/skills"),
}

# Host roots where only dangling symlinks pointing into ~/.agents/skills/* are pruned
# (valid symlinks — whether into shared root or elsewhere — and real entries are preserved).
PRUNE_DANGLING_HOSTS: dict[str, Path] = {
    "config-agents": Path("~/.config/agents/skills"),
}


def shared_root(home: Path | None = None) -> Path:
    configured = os.environ.get(SHARED_ROOT_ENV)
    if configured:
        return Path(configured).expanduser().absolute()
    base = Path.home() if home is None else Path(home).expanduser()
    return (base / ".agents" / "skills").absolute()


def discover_aside_user_roots(home: Path | None = None) -> dict[str, Path]:
    """Dynamically enumerate `~/.aside/u/*/skills/user` roots.

    Keeps the `aside-user` alias for account `"0"` (or the sole account if `"0"`
    is absent), and registers additional accounts as `aside-user-<account>`.
    Returns the default `aside-user -> ~/.aside/u/0/skills/user` mapping when
    `~/.aside/u` has no discovered accounts so `--hosts aside-user` stays valid.
    """
    base = Path.home() if home is None else Path(home).expanduser()
    users_dir = base / ".aside" / "u"
    discovered: list[tuple[str, Path]] = []
    if users_dir.is_dir() and not users_dir.is_symlink():
        for account_dir in sorted(users_dir.iterdir()):
            if account_dir.name.startswith(".") or account_dir.is_symlink() or not account_dir.is_dir():
                continue
            target = account_dir / "skills" / "user"
            if target.is_symlink():
                continue
            discovered.append((account_dir.name, target))
    if not discovered:
        return {"aside-user": base / ".aside" / "u" / "0" / "skills" / "user"}

    out: dict[str, Path] = {}
    account_names = [name for name, _ in discovered]
    primary_account = "0" if "0" in account_names else account_names[0]
    for name, target in discovered:
        key = "aside-user" if name == primary_account else f"aside-user-{name}"
        out[key] = target
    return out


def all_link_hosts(home: Path | None = None) -> dict[str, Path]:
    base = Path.home() if home is None else Path(home).expanduser()
    hosts = {k: base / str(v).removeprefix("~/") for k, v in DEFAULT_LINK_HOSTS.items()}
    hosts.update(discover_aside_user_roots(base))
    return hosts


def all_supported_hosts(home: Path | None = None) -> dict[str, Path]:
    base = Path.home() if home is None else Path(home).expanduser()
    hosts = all_link_hosts(base)
    hosts.update({k: base / str(v).removeprefix("~/") for k, v in SHARED_ROOT_HOSTS.items()})
    hosts.update({k: base / str(v).removeprefix("~/") for k, v in PRUNE_DANGLING_HOSTS.items()})
    return hosts
