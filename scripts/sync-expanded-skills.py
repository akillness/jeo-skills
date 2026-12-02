#!/usr/bin/env python3
"""Synchronize expanded sub-skills from vendored multi-skill packs into skills.json.

Six vendored packs under `.agent-skills/` bundle nested `SKILL.md` sub-skills
that `npx skills add ... --full-depth` expands into host skill roots:
  - mengto-game-skills/agent-skills
  - scenario-skills/skills
  - unity-skills/skills
  - blender-skills/skills
  - artex/skills
  - threejs-game-skills/skills

Top-level `manifest["skills"]` (`skill_count`) stays 1:1 with flat
`.agent-skills/<name>/SKILL.md` entries, `skills.toon`, and `README*.md`.
Nested sub-skills that do not collide with top-level or retired names are
recorded under `manifest["expanded_skills"]` (`expanded_skill_count`).

Usage:
  python3 scripts/sync-expanded-skills.py          # update skills.json in place
  python3 scripts/sync-expanded-skills.py --check  # fail if skills.json has drifted
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import yaml

EXPANDED_PACK_ROOTS: tuple[tuple[str, str], ...] = (
    ("mengto-game-skills", "agent-skills"),
    ("scenario-skills", "skills"),
    ("unity-skills", "skills"),
    ("blender-skills", "skills"),
    ("artex", "skills"),
    ("threejs-game-skills", "skills"),
)


def _safe_yaml_load(text: str) -> Any:
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    return yaml.load(text, Loader=loader)


def _parse_frontmatter(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        raise ValueError(f"{path}: missing YAML frontmatter")
    end = text.find("\n---", 3)
    if end <= 0:
        raise ValueError(f"{path}: unterminated YAML frontmatter")
    data = _safe_yaml_load(text[3:end])
    if not isinstance(data, dict):
        raise ValueError(f"{path}: frontmatter must be a mapping")
    return data


def _build_tags(parent: str, name: str) -> list[str]:
    tags: list[str] = []
    seen: set[str] = set()
    for candidate in (parent, "expanded-skill", *name.split("-")):
        clean = candidate.strip()
        if not clean:
            continue
        key = clean.lower()
        if key in seen:
            continue
        seen.add(key)
        tags.append(clean)
        if len(tags) >= 6:
            break
    return tags


def collect_expanded_skills(repo_root: Path, manifest: dict[str, Any]) -> list[dict[str, Any]]:
    skills_root = repo_root / ".agent-skills"
    top_by_name = {
        row["name"]: row
        for row in manifest.get("skills", [])
        if isinstance(row, dict) and isinstance(row.get("name"), str)
    }
    retired = set(manifest.get("retired_skills", {}).keys())

    collected: dict[str, dict[str, Any]] = {}
    for parent_name, sub_dir in EXPANDED_PACK_ROOTS:
        parent_row = top_by_name.get(parent_name)
        if not parent_row:
            continue
        pack_dir = skills_root / parent_name / sub_dir
        if not pack_dir.is_dir():
            continue
        for skill_md in sorted(pack_dir.rglob("SKILL.md")):
            folder_name = skill_md.parent.name
            if folder_name in top_by_name or folder_name in retired:
                continue
            fm = _parse_frontmatter(skill_md)
            fm_name = str(fm.get("name", "")).strip()
            if fm_name != folder_name:
                raise ValueError(f"{skill_md}: frontmatter name {fm_name!r} != folder {folder_name!r}")
            description = " ".join(str(fm.get("description", "")).split())
            if len(description) < 15:
                raise ValueError(f"{skill_md}: description too short ({len(description)} chars)")
            if folder_name in collected:
                raise ValueError(f"Duplicate expanded skill name {folder_name!r}: {skill_md}")
            rel_source = skill_md.relative_to(skills_root).as_posix()
            collected[folder_name] = {
                "name": folder_name,
                "parent": parent_name,
                "category": parent_row["category"],
                "subcategory": parent_row["subcategory"],
                "interface": parent_row["interface"],
                "path": f"{folder_name}/SKILL.md",
                "source_path": rel_source,
                "tags": _build_tags(parent_name, folder_name),
                "description": description,
            }

    return [collected[name] for name in sorted(collected)]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="verify expanded_skills matches vendored packs without writing")
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()

    repo_root = args.repo_root.resolve()
    manifest_path = repo_root / ".agent-skills" / "skills.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    expected = collect_expanded_skills(repo_root, manifest)

    current_count = manifest.get("expanded_skill_count")
    current_list = manifest.get("expanded_skills")
    drifted = current_count != len(expected) or current_list != expected

    if args.check:
        if drifted:
            print(
                f"expanded_skills drift: current={current_count} expected={len(expected)}",
                file=sys.stderr,
            )
            print("run: python3 scripts/sync-expanded-skills.py", file=sys.stderr)
            return 1
        print(f"expanded_skills up to date: {len(expected)} skills")
        return 0

    if not drifted:
        print(f"expanded_skills already up to date: {len(expected)} skills")
        return 0

    updated: dict[str, Any] = {}
    inserted = False
    for key, value in manifest.items():
        if key in {"expanded_skill_count", "expanded_skills"}:
            continue
        if key == "skills":
            updated["expanded_skill_count"] = len(expected)
            updated[key] = value
            updated["expanded_skills"] = expected
            inserted = True
        else:
            updated[key] = value
    if not inserted:
        updated["expanded_skill_count"] = len(expected)
        updated["expanded_skills"] = expected

    manifest_path.write_text(json.dumps(updated, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"updated expanded_skills in {manifest_path}: {len(expected)} skills")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
