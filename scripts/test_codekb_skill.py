#!/usr/bin/env python3
"""Offline packaging, provenance, and contract tests for the awslabs/codekb skill."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest
import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = ROOT / ".agent-skills"
SKILL_DIR = SKILLS_ROOT / "codekb"
REPO = "awslabs/codekb"
PINNED_COMMIT = "a3cebdfcd7b8378a1595299ec49017e676711f83"
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")

def parse_frontmatter(text: str) -> dict:
    if not text.startswith("---"):
        return {}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}
    return yaml.safe_load(parts[1]) or {}

class CodeKBContractTests(unittest.TestCase):
    def test_preflight_runs_offline_and_matches_manifest(self) -> None:
        source_manifest = json.loads((SKILL_DIR / "references" / "source.json").read_text(encoding="utf-8"))
        self.assertEqual(source_manifest["skill"], "codekb")
        self.assertEqual(source_manifest["repository"], REPO)
        self.assertEqual(source_manifest["commit"], PINNED_COMMIT)
        self.assertEqual(source_manifest["tools"], [{"name": "python3"}, {"name": "uv"}])
        self.assertEqual(len(source_manifest["files"]), 5)

        proc = subprocess.run(
            [sys.executable, str(SKILL_DIR / "scripts" / "preflight.py"), "--json"],
            cwd=str(SKILL_DIR),
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["skill"], "codekb")
        self.assertEqual(payload["repository"], REPO)
        self.assertEqual(payload["expected_commit"], PINNED_COMMIT)
        self.assertFalse(payload["source_checked"])

    def test_skill_files_and_contract(self) -> None:
        manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        by_name = {s["name"]: s for s in manifest["skills"]}
        self.assertIn("codekb", by_name)
        entry = by_name["codekb"]
        self.assertEqual(entry["category"], "engineering")
        self.assertEqual(entry["subcategory"], "code-navigation")
        self.assertEqual(entry["interface"], "cli")

        self.assertTrue((SKILL_DIR / "SKILL.md").is_file())
        self.assertTrue((SKILL_DIR / "SKILL.toon").is_file())
        self.assertTrue((SKILL_DIR / "references" / "upstream.md").is_file())
        self.assertTrue((SKILL_DIR / "references" / "source.json").is_file())
        self.assertTrue((SKILL_DIR / "evals" / "evals.json").is_file())
        self.assertTrue((SKILL_DIR / "scripts" / "preflight.py").is_file())

        fm = parse_frontmatter((SKILL_DIR / "SKILL.md").read_text(encoding="utf-8"))
        self.assertEqual(fm["name"], "codekb")
        self.assertEqual(fm["license"], "Apache-2.0")
        self.assertEqual(fm["metadata"]["upstream_commit"], PINNED_COMMIT)

        evals_data = json.loads((SKILL_DIR / "evals" / "evals.json").read_text(encoding="utf-8"))
        self.assertEqual(evals_data["skill_name"], "codekb")
        self.assertGreaterEqual(len(evals_data["evals"]), 2)

        source_data = json.loads((SKILL_DIR / "references" / "source.json").read_text(encoding="utf-8"))
        for item in source_data["files"]:
            self.assertTrue(HEX64_RE.match(item["sha256"]))
            self.assertTrue(item["url"].startswith(f"https://github.com/{REPO}/blob/{PINNED_COMMIT}/"))

    def test_attribution_and_setup_docs_contain_codekb(self) -> None:
        attribution = (ROOT / "docs" / "attribution.md").read_text(encoding="utf-8")
        setup_doc = (ROOT / "setup-all-skills-prompt.md").read_text(encoding="utf-8")

        self.assertIn("codekb", attribution)
        self.assertIn(REPO, attribution)
        self.assertIn("codekb", setup_doc)
        self.assertIn(REPO, setup_doc)

if __name__ == "__main__":
    unittest.main()
