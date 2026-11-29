#!/usr/bin/env python3
"""Offline packaging, provenance, and preflight contract tests for the 10 emerging AI and agent skills."""
import hashlib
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
    ("captae", "sol1560/Captae"),
    ("agentnative-v2", "agentnativeinc/v2"),
    ("gemini-trading-agents", "51bodila/Gemini-TradingAgents"),
    ("biosignal-llm-rl", "brainintelli/BioSignal-Guided-LLM-Reinforcement-Learning"),
    ("aigc-paper-rewrite", "vanh83ec-sys/aigc-paper-rewrite"),
    ("gguf-radar", "Root0ne/gguf-radar"),
    ("video-watermark-remover", "xuliang2024/video-watermark-remover"),
    ("smartgrow-plant-monitor", "LucasValimPereira/smartgrow-ai-plant-monitor"),
    ("crypto-ai-trading-bot", "Agenord/crypto-ai-trading-bot"),
    ("rpocket-agentower", "mddark826/rpocket-agentower"),
]

HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")

def parse_frontmatter(text: str) -> tuple[dict, str]:
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    _, fm_raw, body = text.split("---", 2)
    return yaml.safe_load(fm_raw), body

class EmergingAiSkillsTest(unittest.TestCase):
    def test_bundle_and_catalog_metadata(self):
        manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        bundle = manifest["bundles"]["emerging-ai-apps"]
        expected_names = [name for name, _ in NEW_SKILLS]
        self.assertEqual(bundle, expected_names)

        skills_by_name = {s["name"]: s for s in manifest["skills"]}
        for name, _ in NEW_SKILLS:
            self.assertIn(name, skills_by_name)
            entry = skills_by_name[name]
            cat = entry["category"]
            sub = entry["subcategory"]
            self.assertIn(name, manifest["categories"][cat])
            self.assertIn(name, manifest["subcategories"][cat][sub])

    def test_skill_files_and_contract(self):
        manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        by_name = {s["name"]: s for s in manifest["skills"]}
        ref_bytes = REFERENCE_PREFLIGHT.read_bytes()

        for name, repo in NEW_SKILLS:
            pkg = SKILLS_ROOT / name
            with self.subTest(skill=name):
                self.assertTrue((pkg / "SKILL.md").is_file())
                self.assertTrue((pkg / "SKILL.toon").is_file())
                self.assertTrue((pkg / "references/upstream.md").is_file())
                self.assertTrue((pkg / "references/source.json").is_file())
                self.assertTrue((pkg / "evals/evals.json").is_file())
                self.assertTrue((pkg / "scripts/preflight.py").is_file())

                self.assertEqual((pkg / "scripts/preflight.py").read_bytes(), ref_bytes)

                fm, body = parse_frontmatter((pkg / "SKILL.md").read_text(encoding="utf-8"))
                self.assertEqual(fm["name"], name)
                desc = fm["description"].strip()
                self.assertGreater(len(desc), 20)
                self.assertIn("allowed-tools", fm)
                self.assertIn("compatibility", fm)
                self.assertIn("license", fm)
                meta = fm["metadata"]
                self.assertEqual(meta["source"], f"https://github.com/{repo}")
                self.assertTrue(HEX40.match(meta["upstream_commit"]))
                self.assertTrue(re.match(r"^\d{4}-\d{2}-\d{2}$", meta["pinned_at"]))

                self.assertIn("## When to use this skill", body)
                self.assertIn("## Instructions", body)
                self.assertIn("## References", body)

                upstream = (pkg / "references/upstream.md").read_text(encoding="utf-8")
                self.assertIn(f"Upstream Provenance: `{repo}`", upstream)
                self.assertIn("## Installation & Setup Channels", upstream)
                self.assertIn("## Key Architecture & Concepts", upstream)
                self.assertIn("## Boundaries & Cross-Routing", upstream)

                evals = json.loads((pkg / "evals/evals.json").read_text(encoding="utf-8"))
                self.assertEqual(evals["skill_name"], name)
                self.assertGreaterEqual(len(evals["evals"]), 2)
                for ev in evals["evals"]:
                    self.assertIn("id", ev)
                    self.assertIn("prompt", ev)
                    self.assertIn("expected_outcome", ev)
                    self.assertIn("assertions", ev)
                    self.assertGreaterEqual(len(ev["assertions"]), 2)

                source = json.loads((pkg / "references/source.json").read_text(encoding="utf-8"))
                self.assertEqual(source["skill"], name)
                self.assertEqual(source["repository"], repo)
                self.assertTrue(HEX40.match(source["commit"]))
                self.assertGreaterEqual(len(source["files"]), 1)
                for f in source["files"]:
                    self.assertTrue(HEX64.match(f["sha256"]))
                    self.assertTrue(f["url"].startswith(f"https://github.com/{repo}/blob/{source['commit']}/"))

                res = subprocess.run([sys.executable, str(pkg / "scripts/preflight.py"), "--json"], capture_output=True, text=True)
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
