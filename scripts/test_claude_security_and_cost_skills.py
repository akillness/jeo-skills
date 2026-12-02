#!/usr/bin/env python3
"""Offline packaging, provenance, and preflight contract tests for the 8 claude-security-and-cost skills."""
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

NEW_SKILLS = [
    ("promptfoo", "promptfoo/promptfoo"),
    ("skills-janitor", "khendzel/skills-janitor"),
    ("skillspector", "NVIDIA/SkillSpector"),
    ("token-optimizer", "alexgreensh/token-optimizer"),
    ("claude-code-router", "musistudio/claude-code-router"),
    ("claude-squeeze", "jongwooish/Claude-Squeeze"),
    ("keploy", "keploy/keploy"),
    ("snyk-agent-scan", "snyk/agent-scan"),
]

HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def parse_frontmatter(text: str) -> tuple[dict, str]:
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    _, fm_raw, body = text.split("---", 2)
    return yaml.safe_load(fm_raw), body


class ClaudeSecurityAndCostTest(unittest.TestCase):
    def test_bundle_and_catalog_metadata(self):
        manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        bundle = manifest["bundles"]["claude-security-and-cost"]
        self.assertEqual(bundle, [name for name, _ in NEW_SKILLS])
        self.assertEqual(manifest["skill_count"], len(manifest["skills"]))
        by_name = {s["name"]: s for s in manifest["skills"]}
        for name, _ in NEW_SKILLS:
            self.assertIn(name, by_name)
            entry = by_name[name]
            self.assertIn(name, manifest["categories"][entry["category"]])
            self.assertIn(name, manifest["subcategories"][entry["category"]][entry["subcategory"]])

    def test_skill_files_and_contract(self):
        manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        ref_bytes = REFERENCE_PREFLIGHT.read_bytes()

        for name, repo in NEW_SKILLS:
            skill_dir = SKILLS_ROOT / name
            self.assertTrue(skill_dir.is_dir(), f"Missing directory: {skill_dir}")

            skill_md = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
            fm, body = parse_frontmatter(skill_md)
            self.assertEqual(fm["name"], name)
            self.assertTrue(fm["description"])
            self.assertEqual(fm["allowed-tools"], "Read Glob Grep Bash")
            self.assertEqual(fm["metadata"]["source"], f"https://github.com/{repo}")
            self.assertTrue(HEX40.match(fm["metadata"]["upstream_commit"]))
            self.assertIn("## When to use this skill", body)
            self.assertIn("## Instructions", body)
            self.assertIn("## References", body)

            toon_text = (skill_dir / "SKILL.toon").read_text(encoding="utf-8")
            self.assertIn(f"name: {name}\n", toon_text)
            self.assertIn(f"source: https://github.com/{repo}\n", toon_text)
            self.assertIn(f"commit: {fm['metadata']['upstream_commit'][:7]}\n", toon_text)

            source_json = json.loads((skill_dir / "references" / "source.json").read_text(encoding="utf-8"))
            self.assertEqual(source_json["skill"], name)
            self.assertEqual(source_json["repository"], repo)
            self.assertEqual(source_json["commit"], fm["metadata"]["upstream_commit"])
            self.assertGreaterEqual(len(source_json["files"]), 1)
            for f in source_json["files"]:
                self.assertTrue(f["path"])
                self.assertTrue(HEX64.match(f["sha256"]))
                self.assertGreater(f["size"], 0)

            upstream_md = (skill_dir / "references" / "upstream.md").read_text(encoding="utf-8")
            self.assertIn(repo, upstream_md)
            self.assertIn(fm["metadata"]["upstream_commit"], upstream_md)

            evals_json = json.loads((skill_dir / "evals" / "evals.json").read_text(encoding="utf-8"))
            self.assertEqual(evals_json["skill_name"], name)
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
            self.assertEqual(proc.returncode, 0, f"Preflight failed for {name}: {proc.stderr}")
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["skill"], name)
            self.assertEqual(payload["status"], "ok")

    def test_attribution_and_setup_docs(self):
        attribution = (ROOT / "docs" / "attribution.md").read_text(encoding="utf-8")
        setup_doc = (ROOT / "setup-all-skills-prompt.md").read_text(encoding="utf-8")

        self.assertIn("## Claude security and cost optimization operators", attribution)
        self.assertIn("claude-security-and-cost", attribution)
        self.assertIn("### Claude Security & Cost Optimization Operators (On-Demand, 8 Curated Repositories)", setup_doc)

        for name, repo in NEW_SKILLS:
            self.assertIn(f"`{name}`", attribution)
            self.assertIn(repo, attribution)
            self.assertIn(f"[`{name}`]", setup_doc)
            self.assertIn(repo, setup_doc)


if __name__ == "__main__":
    unittest.main()
