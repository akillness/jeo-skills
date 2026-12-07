#!/usr/bin/env python3
"""Offline packaging, provenance, and preflight contract tests for the agentic-attack-detections skill."""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = ROOT / ".agent-skills"
REFERENCE_PREFLIGHT = SKILLS_ROOT / "beads" / "scripts" / "preflight.py"

NAME = "agentic-attack-detections"
REPO = "ThreatDefence/agentic-attack-detections"

HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def parse_frontmatter(text: str) -> tuple[dict, str]:
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    _, fm_raw, body = text.split("---", 2)
    return yaml.safe_load(fm_raw), body


class AgenticAttackDetectionsSkillTest(unittest.TestCase):
    def test_catalog_metadata(self):
        manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["skill_count"], len(manifest["skills"]))
        by_name = {s["name"]: s for s in manifest["skills"]}
        self.assertIn(NAME, by_name)
        entry = by_name[NAME]
        self.assertEqual(entry["category"], "infrastructure")
        self.assertEqual(entry["subcategory"], "security")
        self.assertIn(NAME, manifest["categories"]["infrastructure"])
        self.assertIn(NAME, manifest["subcategories"]["infrastructure"]["security"])

    def test_skill_files_and_contract(self):
        ref_bytes = REFERENCE_PREFLIGHT.read_bytes()
        skill_dir = SKILLS_ROOT / NAME
        self.assertTrue(skill_dir.is_dir(), f"Missing directory: {skill_dir}")

        skill_md = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        fm, body = parse_frontmatter(skill_md)
        self.assertEqual(fm["name"], NAME)
        self.assertTrue(fm["description"])
        self.assertLess(len(fm["description"]), 1024)
        self.assertEqual(fm["allowed-tools"], "Read Glob Grep Bash")
        self.assertEqual(fm["metadata"]["source"], f"https://github.com/{REPO}")
        self.assertTrue(HEX40.match(fm["metadata"]["upstream_commit"]))
        self.assertIn("## When to use this skill", body)
        self.assertIn("## Instructions", body)
        self.assertIn("## References", body)

        toon_path = skill_dir / "SKILL.toon"
        self.assertTrue(toon_path.is_file())
        toon_bytes = toon_path.read_bytes()
        self.assertLessEqual(len(toon_bytes), 1536, f"SKILL.toon exceeds 1536B for {NAME}")
        self.assertIn(NAME, toon_bytes.decode("utf-8"))

        source_json = json.loads((skill_dir / "references" / "source.json").read_text(encoding="utf-8"))
        self.assertEqual(source_json["skill"], NAME)
        self.assertEqual(source_json["repository"], REPO)
        self.assertEqual(source_json["commit"], fm["metadata"]["upstream_commit"])
        self.assertGreaterEqual(len(source_json["files"]), 3)
        for f in source_json["files"]:
            self.assertTrue(f["path"])
            self.assertTrue(HEX64.match(f["sha256"]))
            self.assertGreater(f["size"], 0)

        upstream_md = (skill_dir / "references" / "upstream.md").read_text(encoding="utf-8")
        self.assertIn(REPO, upstream_md)
        self.assertIn(fm["metadata"]["upstream_commit"], upstream_md)

        evals_json = json.loads((skill_dir / "evals" / "evals.json").read_text(encoding="utf-8"))
        self.assertEqual(evals_json["skill_name"], NAME)
        self.assertGreaterEqual(len(evals_json["evals"]), 2)
        for ev in evals_json["evals"]:
            self.assertTrue(ev["id"])
            self.assertTrue(ev["prompt"])
            self.assertTrue(ev["expected_outcome"])
            self.assertGreaterEqual(len(ev["assertions"]), 1)

        preflight_py = skill_dir / "scripts" / "preflight.py"
        self.assertTrue(preflight_py.is_file())
        self.assertEqual(preflight_py.read_bytes(), ref_bytes)

        cmd = [sys.executable, str(preflight_py), "--json"]
        proc = subprocess.run(cmd, cwd=str(skill_dir), capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, f"Preflight failed: {proc.stderr}")
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["skill"], NAME)
        self.assertEqual(payload["status"], "ok")

    def test_attribution_and_setup_docs(self):
        attribution = (ROOT / "docs" / "attribution.md").read_text(encoding="utf-8")
        setup_doc = (ROOT / "setup-all-skills-prompt.md").read_text(encoding="utf-8")
        source_json = json.loads((SKILLS_ROOT / NAME / "references" / "source.json").read_text(encoding="utf-8"))

        self.assertIn("## Agentic attack detections operator", attribution)
        self.assertIn(f"`{NAME}`", attribution)
        self.assertIn(REPO, attribution)
        self.assertIn(f"https://github.com/{REPO}/tree/{source_json['commit']}", attribution)

        self.assertIn("### Agentic Attack Detections (On-Demand)", setup_doc)
        self.assertIn(f"[`{NAME}`]", setup_doc)
        self.assertIn(REPO, setup_doc)


if __name__ == "__main__":
    unittest.main()
