#!/usr/bin/env python3
"""Offline packaging, provenance, and contract tests for the datadog-labs/ephyra skill."""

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
SKILL_DIR = SKILLS_ROOT / "ephyra"
REFERENCE_PREFLIGHT = SKILLS_ROOT / "beads" / "scripts" / "preflight.py"
PINNED_COMMIT = "e80b0cafb23432b3f4952424c3627fe2b4538436"
REPO = "datadog-labs/ephyra"

HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")

def parse_frontmatter(text: str) -> tuple[dict, str]:
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    _, fm_raw, body = text.split("---", 2)
    return yaml.safe_load(fm_raw), body

class EphyraSkillContractTest(unittest.TestCase):
    def test_preflight_runs_offline_and_matches_manifest(self) -> None:
        source_manifest = json.loads((SKILL_DIR / "references" / "source.json").read_text(encoding="utf-8"))
        self.assertEqual(source_manifest["skill"], "ephyra")
        self.assertEqual(source_manifest["repository"], REPO)
        self.assertEqual(source_manifest["commit"], PINNED_COMMIT)
        self.assertEqual(len(source_manifest["files"]), 5)

        ref_bytes = REFERENCE_PREFLIGHT.read_bytes()
        self.assertEqual((SKILL_DIR / "scripts" / "preflight.py").read_bytes(), ref_bytes)

        proc = subprocess.run(
            [sys.executable, str(SKILL_DIR / "scripts" / "preflight.py"), "--json"],
            cwd=str(SKILL_DIR),
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["skill"], "ephyra")
        self.assertEqual(payload["repository"], REPO)
        self.assertEqual(payload["expected_commit"], PINNED_COMMIT)

    def test_frontmatter_and_evals(self) -> None:
        fm, body = parse_frontmatter((SKILL_DIR / "SKILL.md").read_text(encoding="utf-8"))
        self.assertEqual(fm["name"], "ephyra")
        self.assertIn("allowed-tools", fm)
        self.assertIn("compatibility", fm)
        self.assertEqual(fm["license"], "MIT")
        self.assertEqual(fm["metadata"]["source"], f"https://github.com/{REPO}")
        self.assertEqual(fm["metadata"]["upstream_commit"], PINNED_COMMIT)

        self.assertIn("## When to use this skill", body)
        self.assertIn("## Instructions", body)
        self.assertIn("## References", body)

        evals = json.loads((SKILL_DIR / "evals" / "evals.json").read_text(encoding="utf-8"))
        self.assertEqual(evals["skill_name"], "ephyra")
        self.assertGreaterEqual(len(evals["evals"]), 2)
        for ev in evals["evals"]:
            self.assertIn("id", ev)
            self.assertIn("prompt", ev)
            self.assertIn("expected_outcome", ev)
            self.assertGreaterEqual(len(ev["assertions"]), 2)

    def test_catalog_and_attribution_sync(self) -> None:
        manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        skills_by_name = {s["name"]: s for s in manifest["skills"]}
        self.assertIn("ephyra", skills_by_name)
        entry = skills_by_name["ephyra"]
        self.assertEqual(entry["category"], "engineering")
        self.assertEqual(entry["subcategory"], "testing")
        self.assertIn("ephyra", manifest["categories"]["engineering"])
        self.assertIn("ephyra", manifest["subcategories"]["engineering"]["testing"])

        attribution = (ROOT / "docs/attribution.md").read_text(encoding="utf-8")
        setup_doc = (ROOT / "setup-all-skills-prompt.md").read_text(encoding="utf-8")
        self.assertIn("`ephyra`", attribution)
        self.assertIn(REPO, attribution)
        self.assertIn("ephyra", setup_doc)
        self.assertIn(REPO, setup_doc)

if __name__ == "__main__":
    unittest.main()
