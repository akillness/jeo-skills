#!/usr/bin/env python3
"""Deterministically generate compact SKILL.toon summaries from SKILL.md."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

MAX_BYTES = 1536
REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / ".agent-skills"
CATALOG_PATH = SKILLS_DIR / "skills.json"


def normalize_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def strip_md(text: str) -> str:
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"\*([^*]+)\*", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return normalize_ws(text)


def parse_frontmatter(raw: str) -> tuple[dict[str, str], str]:
    if not raw.startswith("---"):
        return {}, raw
    parts = raw.split("---", 2)
    if len(parts) < 3:
        return {}, raw
    fm_block, body = parts[1], parts[2]
    fm: dict[str, str] = {}
    current_key: str | None = None
    for line in fm_block.splitlines():
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if m:
            current_key = m.group(1).strip()
            val = m.group(2).strip().strip('"').strip("'")
            if val in ("|", ">", "|-", ">-"):
                fm[current_key] = ""
            else:
                fm[current_key] = val
        elif current_key and line.startswith((" ", "\t")):
            fm[current_key] = normalize_ws(f"{fm[current_key]} {line.strip()}")
    return fm, body


def parse_sections(body: str) -> list[tuple[str, list[str]]]:
    sections: list[tuple[str, list[str]]] = []
    heading = ""
    lines: list[str] = []
    in_code = False
    for raw_line in body.splitlines():
        if raw_line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        hm = re.match(r"^#{1,3}\s+(.+)$", raw_line.strip())
        if hm:
            if heading or lines:
                sections.append((heading, lines))
            heading = strip_md(hm.group(1))
            lines = []
        else:
            lines.append(raw_line)
    if heading or lines:
        sections.append((heading, lines))
    return sections


def extract_bullets(lines: list[str], limit: int = 6) -> list[str]:
    items: list[str] = []
    for line in lines:
        s = line.strip()
        m = re.match(r"^(?:[-*+]|\d+[.)])\s+(.+)$", s)
        if m:
            cleaned = strip_md(m.group(1)).rstrip(".,;:")
            if cleaned and len(cleaned) >= 3:
                items.append(cleaned[:110])
        if len(items) >= limit:
            break
    return items


def load_catalog_meta() -> dict[str, dict]:
    if not CATALOG_PATH.exists():
        return {}
    try:
        data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        return {
            item["name"]: item
            for item in data.get("skills", [])
            if isinstance(item, dict) and item.get("name")
        }
    except Exception:
        return {}


def build_toon(skill_dir: Path, catalog_meta: dict[str, dict]) -> str:
    skill_md = skill_dir / "SKILL.md"
    raw = skill_md.read_text(encoding="utf-8", errors="replace")
    fm, body = parse_frontmatter(raw)
    name = fm.get("name") or skill_dir.name
    desc = strip_md(fm.get("description") or f"Skill {name}")[:220]

    meta = catalog_meta.get(name, {})
    kw_tokens: list[str] = []
    for tok in [name, meta.get("category", ""), meta.get("subcategory", "")]:
        if tok:
            kw_tokens.append(str(tok).strip().lower())
    for tag in meta.get("tags", []) or []:
        t = str(tag).strip().lower()
        if t:
            kw_tokens.append(t)
    seen_kw: set[str] = set()
    keywords: list[str] = []
    for tok in kw_tokens:
        if tok and tok not in seen_kw:
            seen_kw.add(tok)
            keywords.append(tok)
    g_line = " ".join(keywords[:12]) or name

    sections = parse_sections(body)
    u_items: list[str] = []
    s_items: list[str] = []
    r_items: list[str] = []

    for heading, lines in sections:
        hl = heading.lower()
        if not u_items and re.search(r"\b(when to use|triggers?|use when|capabilit|overview)\b", hl):
            u_items.extend(extract_bullets(lines, 5))
        elif not s_items and re.search(r"\b(workflow|steps?|process|how to|procedure|instructions?)\b", hl):
            s_items.extend(extract_bullets(lines, 6))
        elif not r_items and re.search(r"\b(rules?|constraints?|boundar|route-?outs?|non-?goals?|do not|anti-?patterns?)\b", hl):
            r_items.extend(extract_bullets(lines, 4))

    if not u_items:
        for _, lines in sections:
            u_items = extract_bullets(lines, 4)
            if u_items:
                break
    if not u_items:
        u_items = [desc[:100]]

    if not s_items:
        headings = [h for h, _ in sections if h and h.lower() != name.lower()]
        s_items = [h[:90] for h in headings[:5]] or ["Analyze task and apply skill"]

    if not r_items:
        r_items = ["Follow repository conventions and verify changes"]

    def render(u_list: list[str], s_list: list[str], r_list: list[str], d_str: str, g_str: str) -> str:
        out = [f"N:{name}", f"D:{d_str}", f"G:{g_str}"]
        out.append(f"U[{len(u_list)}]:")
        out.extend(f"  {item}" for item in u_list)
        out.append(f"S[{len(s_list)}]{{n,action}}:")
        out.extend(f"  {idx},{item.replace(',', ';')}" for idx, item in enumerate(s_list, 1))
        out.append(f"R[{len(r_list)}]:")
        out.extend(f"  {item}" for item in r_list)
        return "\n".join(out) + "\n"

    text = render(u_items, s_items, r_items, desc, g_line)
    while len(text.encode("utf-8")) > MAX_BYTES:
        if len(r_items) > 1:
            r_items.pop()
        elif len(s_items) > 2:
            s_items.pop()
        elif len(u_items) > 1:
            u_items.pop()
        elif len(desc) > 80:
            desc = desc[: len(desc) - 20].rstrip()
        else:
            g_line = " ".join(g_line.split()[:4])
            text = render(u_items, s_items, r_items, desc, g_line)
            break
        text = render(u_items, s_items, r_items, desc, g_line)
    return text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate compact SKILL.toon files from SKILL.md.")
    parser.add_argument("--check", action="store_true", help="Exit non-zero if targeted SKILL.toon files are missing.")
    parser.add_argument("--dry-run", action="store_true", help="Show planned writes without modifying files.")
    parser.add_argument("--missing-only", action="store_true", help="Only process skills missing SKILL.toon.")
    parser.add_argument("--write", action="store_true", help="Write generated SKILL.toon files.")
    parser.add_argument("--stats", action="store_true", help="Print coverage and size statistics.")
    args = parser.parse_args(argv)

    catalog_meta = load_catalog_meta()
    skill_dirs = sorted(
        d for d in SKILLS_DIR.iterdir() if d.is_dir() and (d / "SKILL.md").is_file()
    )

    existing = 0
    missing = 0
    written = 0
    max_bytes = 0
    pending: list[Path] = []

    for d in skill_dirs:
        toon_path = d / "SKILL.toon"
        has_toon = toon_path.is_file()
        if has_toon:
            existing += 1
            if args.missing_only:
                continue
        else:
            missing += 1

        content = build_toon(d, catalog_meta)
        size = len(content.encode("utf-8"))
        if size > max_bytes:
            max_bytes = size

        if args.write and not args.dry_run:
            toon_path.write_text(content, encoding="utf-8")
            written += 1
        elif not has_toon:
            pending.append(toon_path)

    if args.stats or args.dry_run or args.write or args.check:
        print(
            f"skills={len(skill_dirs)} existing={existing} missing={missing} "
            f"written={written} pending={len(pending)} max_bytes={max_bytes}"
        )

    if args.check and missing:
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
