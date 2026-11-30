#!/usr/bin/env python3
"""Offline packaging, provenance, and preflight contract tests for the 100x-engineer skill."""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / ".agent-skills" / "100x-engineer"
REPO = "DeadInternetStudios/100x-engineer-skill"
COMMIT = "b3e610e494efe59ba4a1c1391d8e7e6d8094d38c"
HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")


class HundredXEngineerTest(unittest.TestCase):
    def test_manifest_entry(self):
        manifest = json.loads((ROOT / ".agent-skills" / "skills.json").read_text(encoding="utf-8"))
        entry = next(s for s in manifest["skills"] if s["name"] == "100x-engineer")
        self.assertEqual(entry["category"], "engineering")
        self.assertEqual(entry["subcategory"], "code-quality")
        self.assertEqual(manifest["skill_count"], len(manifest["skills"]))
        self.assertIn("100x-engineer", manifest["categories"]["engineering"])
        self.assertIn("100x-engineer", manifest["subcategories"]["engineering"]["code-quality"])

    def test_skill_contract(self):
        for rel in ("SKILL.md", "SKILL.toon", "references/upstream.md",
                    "references/source.json", "evals/evals.json", "scripts/preflight.py"):
            self.assertTrue((SKILL_DIR / rel).is_file(), rel)
        text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        _, fm_raw, body = text.split("---", 2)
        fm = yaml.safe_load(fm_raw)
        self.assertEqual(fm["name"], "100x-engineer")
        self.assertEqual(fm["metadata"]["source"], f"https://github.com/{REPO}")
        self.assertEqual(fm["metadata"]["upstream_commit"], COMMIT)
        self.assertEqual(fm["license"], "MIT")
        for heading in ("## When to use this skill", "## Instructions", "## References"):
            self.assertIn(heading, body)
        source = json.loads((SKILL_DIR / "references" / "source.json").read_text(encoding="utf-8"))
        self.assertEqual(source["repository"], REPO)
        self.assertEqual(source["commit"], COMMIT)
        self.assertTrue(HEX40.match(source["commit"]))
        for f in source["files"]:
            self.assertTrue(HEX64.match(f["sha256"]))
            self.assertEqual(f["url"], f"https://github.com/{REPO}/blob/{COMMIT}/{f['path']}")
        evals = json.loads((SKILL_DIR / "evals" / "evals.json").read_text(encoding="utf-8"))
        self.assertEqual(evals["skill_name"], "100x-engineer")
        self.assertGreaterEqual(len(evals["evals"]), 2)
        for ev in evals["evals"]:
            self.assertGreaterEqual(len(ev["assertions"]), 2)
        proc = subprocess.run([sys.executable, str(SKILL_DIR / "scripts" / "preflight.py"), "--json"],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["skill"], "100x-engineer")

    def test_docs_sync(self):
        setup_doc = (ROOT / "setup-all-skills-prompt.md").read_text(encoding="utf-8")
        attribution = (ROOT / "docs" / "attribution.md").read_text(encoding="utf-8")
        self.assertIn("100x-engineer", setup_doc)
        self.assertIn(REPO, setup_doc)
        self.assertIn("`100x-engineer`", attribution)
        self.assertIn(REPO, attribution)


if __name__ == "__main__":
    unittest.main()
