#!/usr/bin/env python3
"""Offline packaging, provenance, and preflight contract tests for the 10 community-ai-tools skills."""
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
    ("pokerwise-ai-trainer", "Clasponpierce/pokerwise-ai-trainer"),
    ("caldrin-search-oss", "ankurmans/caldrin-search-oss"),
    ("es-ine-mcp", "es-ine/mcp"),
    ("ai-api-proxy", "MathewJames044/ai-api-proxy"),
    ("gemini-pro-engine", "idjqhs/gemini-pro-engine"),
    ("ai-nsfw-art-generator", "zsedrtgyhjn/ai-nsfw-art-generator"),
    ("signal-ai-chatbot", "shravanxx/signal-ai-chatbot"),
    ("ai-youtube-shorts-generator", "diaaothman5/ai-youtube-shorts-generator"),
    ("3ds-max-modeling-suite", "SenpaiSpider664/3ds-max-modeling-suite"),
    ("memochka-telegram-bot", "mlksbry16-prog/memochka-telegram-bot"),
]

HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def parse_frontmatter(text: str) -> tuple[dict, str]:
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    _, fm_raw, body = text.split("---", 2)
    return yaml.safe_load(fm_raw), body


class CommunityAiToolsTest(unittest.TestCase):
    def test_bundle_and_catalog_metadata(self):
        manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        bundle = manifest["bundles"]["community-ai-tools"]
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
            pkg = SKILLS_ROOT / name
            with self.subTest(skill=name):
                for rel in ("SKILL.md", "SKILL.toon", "references/upstream.md",
                            "references/source.json", "evals/evals.json", "scripts/preflight.py"):
                    self.assertTrue((pkg / rel).is_file(), rel)
                self.assertEqual((pkg / "scripts/preflight.py").read_bytes(), ref_bytes)
                fm, body = parse_frontmatter((pkg / "SKILL.md").read_text(encoding="utf-8"))
                self.assertEqual(fm["name"], name)
                self.assertGreater(len(fm["description"].strip()), 20)
                for key in ("allowed-tools", "compatibility", "license"):
                    self.assertIn(key, fm)
                meta = fm["metadata"]
                self.assertEqual(meta["source"], f"https://github.com/{repo}")
                self.assertTrue(HEX40.match(meta["upstream_commit"]))
                self.assertTrue(re.match(r"^\d{4}-\d{2}-\d{2}$", meta["pinned_at"]))
                for heading in ("## When to use this skill", "## Instructions", "## References"):
                    self.assertIn(heading, body)
                upstream = (pkg / "references/upstream.md").read_text(encoding="utf-8")
                self.assertIn(f"Upstream Provenance: `{repo}`", upstream)
                for heading in ("## Installation & Setup Channels", "## Key Architecture & Concepts",
                                "## Boundaries & Cross-Routing"):
                    self.assertIn(heading, upstream)
                evals = json.loads((pkg / "evals/evals.json").read_text(encoding="utf-8"))
                self.assertEqual(evals["skill_name"], name)
                self.assertGreaterEqual(len(evals["evals"]), 2)
                for ev in evals["evals"]:
                    for key in ("id", "prompt", "expected_outcome", "assertions"):
                        self.assertIn(key, ev)
                    self.assertGreaterEqual(len(ev["assertions"]), 2)
                source = json.loads((pkg / "references/source.json").read_text(encoding="utf-8"))
                self.assertEqual(source["skill"], name)
                self.assertEqual(source["repository"], repo)
                self.assertTrue(HEX40.match(source["commit"]))
                self.assertGreaterEqual(len(source["files"]), 1)
                for f in source["files"]:
                    self.assertTrue(HEX64.match(f["sha256"]))
                    self.assertTrue(f["url"].startswith(f"https://github.com/{repo}/blob/{source['commit']}/"))
                res = subprocess.run([sys.executable, str(pkg / "scripts/preflight.py"), "--json"],
                                     capture_output=True, text=True)
                self.assertEqual(res.returncode, 0, f"preflight failed for {name}: {res.stderr}")
                payload = json.loads(res.stdout)
                self.assertEqual(payload["status"], "ok")
                self.assertEqual(payload["skill"], name)

    def test_sync_attribution_and_setup(self):
        attribution = (ROOT / "docs/attribution.md").read_text(encoding="utf-8")
        setup_doc = (ROOT / "setup-all-skills-prompt.md").read_text(encoding="utf-8")
        for name, repo in NEW_SKILLS:
            self.assertIn(f"`{name}`", attribution)
            self.assertIn(repo, attribution)
            self.assertIn(name, setup_doc)
            self.assertIn(repo, setup_doc)


if __name__ == "__main__":
    unittest.main()
