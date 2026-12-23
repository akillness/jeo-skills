#!/usr/bin/env python3
"""Offline contract checks for the 6 game balance & economy operator skills."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = REPO_ROOT / ".agent-skills"
REFERENCE_PREFLIGHT = SKILLS_ROOT / "beads" / "scripts" / "preflight.py"

HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
REL_ESCAPE_LINK = re.compile(r"\]\(\.\./")

BUNDLE_MEMBERS = [
    "game-balance-check",
    "game-economy-designer",
    "headless-game-balance",
    "mechflow",
    "geevo-game-economies",
    "machinations-game-economy",
]

GITHUB_SKILLS = {
    "game-balance-check": {
        "repo": "NVlabs/Skill2Env",
        "branch": "main",
        "commit": "8cef4aeeb1e859a9ea9b8963e13af981672724fe",
        "license": "MIT AND Apache-2.0",
        "category": "game",
        "subcategory": "design-ui",
        "interface": "workflow",
        "file_count": 7,
        "caveat_tokens": ["AlterLab_GameForge", "THIRD_PARTY_NOTICES.md", "hard sink", "P90"],
    },
    "game-economy-designer": {
        "repo": "NVlabs/Skill2Env",
        "branch": "main",
        "commit": "8cef4aeeb1e859a9ea9b8963e13af981672724fe",
        "license": "MIT AND Apache-2.0",
        "category": "game",
        "subcategory": "design-ui",
        "interface": "workflow",
        "file_count": 7,
        "caveat_tokens": ["AlterLab_GameForge", "THIRD_PARTY_NOTICES.md", "legal counsel", "tuning valves"],
    },
    "headless-game-balance": {
        "repo": "nitzangames/headless-game-balance",
        "branch": "main",
        "commit": "0b0a759c5ad446d5d677da52721d2ce6203b503d",
        "license": "MIT",
        "category": "game",
        "subcategory": "qa-performance",
        "interface": "workflow",
        "file_count": 5,
        "caveat_tokens": ["paired-seed", "summarize_runs.py", "policy", "determinism"],
    },
    "mechflow": {
        "repo": "Yalton/mechflow",
        "branch": "main",
        "commit": "feea59b423ce6e79fef9b6643970eab4f6e2005b",
        "license": "MIT",
        "category": "game",
        "subcategory": "tooling",
        "interface": "mcp",
        "file_count": 8,
        "caveat_tokens": ["127.0.0.1", "resolveWithin", "AST evaluator", "sweep_boundaries"],
    },
    "geevo-game-economies": {
        "repo": "FlorianRupp/GEEvo-game-economies",
        "branch": "master",
        "commit": "89485fdfde4dbdffba5d228f6cc352bac7056cde",
        "license": "MIT",
        "category": "game",
        "subcategory": "tooling",
        "interface": "library",
        "file_count": 7,
        "caveat_tokens": ["pickle.load()", "np.random.randint(1)", "positive feedback", "master"],
    },
}

WEB_SKILL = "machinations-game-economy"


def parse_frontmatter(text: str) -> tuple[dict, str]:
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    _, fm_raw, body = text.split("---", 2)
    return yaml.safe_load(fm_raw), body


class GameBalanceEconomySkillsTests(unittest.TestCase):
    def test_manifest_bundle_relationships_and_taxonomy(self) -> None:
        manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["skill_count"], len(manifest["skills"]))
        self.assertGreaterEqual(manifest["skill_count"], 624)

        by_name = {s["name"]: s for s in manifest["skills"]}
        for skill in BUNDLE_MEMBERS:
            self.assertIn(skill, by_name)

        self.assertEqual(manifest["bundles"]["game-balance-economy"], BUNDLE_MEMBERS)
        group = manifest["relationship_groups"]["game-balance-and-economy"]
        self.assertEqual(group["mode"], "adjacent")
        for member in BUNDLE_MEMBERS + ["game-design-theory", "experience-engine", "game-demo-feedback-triage"]:
            self.assertIn(member, group["members"])

        for name, cfg in GITHUB_SKILLS.items():
            entry = by_name[name]
            self.assertEqual(entry["category"], cfg["category"])
            self.assertEqual(entry["subcategory"], cfg["subcategory"])
            self.assertEqual(entry["interface"], cfg["interface"])
            self.assertIn(name, manifest["categories"][cfg["category"]])
            self.assertIn(name, manifest["subcategories"][cfg["category"]][cfg["subcategory"]])

        web_entry = by_name[WEB_SKILL]
        self.assertEqual(web_entry["category"], "game")
        self.assertEqual(web_entry["subcategory"], "design-ui")
        self.assertEqual(web_entry["interface"], "service")
        self.assertIn(WEB_SKILL, manifest["categories"]["game"])
        self.assertIn(WEB_SKILL, manifest["subcategories"]["game"]["design-ui"])

    def test_github_skills_structure_toon_source_pins_and_caveats(self) -> None:
        ref_bytes = REFERENCE_PREFLIGHT.read_bytes()
        for name, cfg in GITHUB_SKILLS.items():
            with self.subTest(skill=name):
                sdir = SKILLS_ROOT / name
                for rel in (
                    "SKILL.md",
                    "SKILL.toon",
                    "references/upstream.md",
                    "references/source.json",
                    "evals/evals.json",
                    "scripts/preflight.py",
                ):
                    self.assertTrue((sdir / rel).is_file(), f"Missing {name}/{rel}")

                skill_md = (sdir / "SKILL.md").read_text(encoding="utf-8")
                fm, body = parse_frontmatter(skill_md)
                self.assertEqual(fm["name"], name)
                collapsed_desc = " ".join(str(fm["description"]).split())
                self.assertLessEqual(len(collapsed_desc), 1024)
                self.assertNotIn("|", collapsed_desc)
                self.assertEqual(fm["allowed-tools"], "Read Glob Grep Bash")
                self.assertEqual(fm["license"], cfg["license"])
                self.assertEqual(fm["metadata"]["source"], f"https://github.com/{cfg['repo']}")
                self.assertEqual(fm["metadata"]["upstream_commit"], cfg["commit"])
                if name in ("game-balance-check", "game-economy-designer"):
                    self.assertEqual(fm["metadata"]["upstream_subpath"], f"SkillHub/skills/{name}")
                if name == "geevo-game-economies":
                    self.assertEqual(fm["metadata"]["upstream_branch"], "master")

                self.assertIsNone(REL_ESCAPE_LINK.search(skill_md), f"{name}/SKILL.md contains ../ link")
                for section in (
                    "## When to use this skill",
                    "## Instructions",
                    "## Examples",
                    "## Best practices",
                    "## References",
                ):
                    self.assertIn(section, body)
                for token in cfg["caveat_tokens"]:
                    self.assertIn(token, body, f"{name}/SKILL.md missing caveat token {token!r}")

                toon_bytes = (sdir / "SKILL.toon").read_bytes()
                self.assertLessEqual(len(toon_bytes), 1536, f"{name}/SKILL.toon exceeds 1536B")
                self.assertTrue(toon_bytes.decode("utf-8").startswith(f"N:{name}\n"))

                src = json.loads((sdir / "references" / "source.json").read_text(encoding="utf-8"))
                self.assertEqual(src["schema_version"], 1)
                self.assertEqual(src["skill"], name)
                self.assertEqual(src["repository"], cfg["repo"])
                self.assertEqual(src["branch"], cfg["branch"])
                self.assertEqual(src["commit"], cfg["commit"])
                self.assertTrue(HEX40.match(src["commit"]))
                self.assertEqual(src["license"], cfg["license"])
                self.assertEqual(len(src["files"]), cfg["file_count"])
                for item in src["files"]:
                    self.assertTrue(HEX64.match(item["sha256"]), f"Bad hash in {name}/{item['path']}")
                    self.assertGreater(item["size"], 0)
                    self.assertEqual(
                        item["url"],
                        f"https://github.com/{cfg['repo']}/blob/{cfg['commit']}/{item['path']}",
                    )

                evals = json.loads((sdir / "evals" / "evals.json").read_text(encoding="utf-8"))
                self.assertEqual(evals["skill_name"], name)
                self.assertGreaterEqual(len(evals["evals"]), 4)
                for ev in evals["evals"]:
                    self.assertTrue(ev["prompt"])
                    self.assertTrue(ev["expected_output"])
                    self.assertGreaterEqual(len(ev["assertions"]), 2)

                preflight_py = sdir / "scripts" / "preflight.py"
                self.assertTrue(preflight_py.stat().st_mode & stat.S_IXUSR)
                self.assertEqual(preflight_py.read_bytes(), ref_bytes)

    def test_machinations_web_platform_skill_contract(self) -> None:
        sdir = SKILLS_ROOT / WEB_SKILL
        for rel in (
            "SKILL.md",
            "SKILL.toon",
            "references/upstream.md",
            "references/source.json",
            "evals/evals.json",
            "scripts/preflight.py",
        ):
            self.assertTrue((sdir / rel).is_file(), f"Missing {WEB_SKILL}/{rel}")

        skill_md = (sdir / "SKILL.md").read_text(encoding="utf-8")
        fm, body = parse_frontmatter(skill_md)
        self.assertEqual(fm["name"], WEB_SKILL)
        self.assertEqual(fm["license"], "Proprietary")
        self.assertEqual(fm["allowed-tools"], "Read Glob Grep Bash")
        self.assertEqual(fm["metadata"]["source"], "https://machinations.io/selected-models/game-economy")
        self.assertEqual(fm["metadata"]["source_type"], "web-platform")
        self.assertEqual(fm["metadata"]["terms_effective_date"], "2026-12-08")
        self.assertNotIn("upstream_commit", fm["metadata"])
        self.assertIsNone(REL_ESCAPE_LINK.search(skill_md))
        for token in ("CC0-1.0", "https://my.machinations.io/mcp", "Terms §9", "Terms §13", "Forecast"):
            self.assertIn(token, body)

        toon_bytes = (sdir / "SKILL.toon").read_bytes()
        self.assertLessEqual(len(toon_bytes), 1536)
        self.assertTrue(toon_bytes.decode("utf-8").startswith(f"N:{WEB_SKILL}\n"))

        src = json.loads((sdir / "references" / "source.json").read_text(encoding="utf-8"))
        self.assertEqual(src["schema_version"], 1)
        self.assertEqual(src["source_type"], "web-platform")
        self.assertEqual(src["skill"], WEB_SKILL)
        self.assertEqual(src["license"], "Proprietary")
        self.assertNotIn("repository", src)
        self.assertNotIn("commit", src)
        self.assertEqual(src["mcp_endpoint"], "https://my.machinations.io/mcp")
        self.assertEqual(len(src["selected_models"]), 5)
        self.assertGreaterEqual(len(src["public_pages"]), 5)

        preflight_py = sdir / "scripts" / "preflight.py"
        self.assertTrue(preflight_py.stat().st_mode & stat.S_IXUSR)
        proc = subprocess.run(
            [sys.executable, "-B", str(preflight_py), "--json"],
            cwd=str(sdir),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["scope"], "offline-web-platform")
        self.assertEqual(data["status"], "ok")
        self.assertEqual(data["skill"], WEB_SKILL)
        self.assertEqual(data["license"], "Proprietary")
        self.assertFalse(data["runtime_verified"])
        self.assertFalse(data["source_checked"])
        self.assertEqual(data["selected_model_count"], 5)

    def test_github_preflight_offline_and_synthetic_repo(self) -> None:
        tmp_base = "/private/tmp" if Path("/private/tmp").is_dir() else tempfile.gettempdir()
        for name in GITHUB_SKILLS:
            with self.subTest(skill=name):
                preflight_py = SKILLS_ROOT / name / "scripts" / "preflight.py"
                proc = subprocess.run(
                    [sys.executable, "-B", str(preflight_py), "--json"],
                    cwd=str(SKILLS_ROOT / name),
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                data = json.loads(proc.stdout)
                self.assertEqual(data["skill"], name)
                self.assertEqual(data["status"], "ok")
                self.assertFalse(data["runtime_verified"])
                self.assertFalse(data["source_checked"])

                manifest = json.loads((SKILLS_ROOT / name / "references" / "source.json").read_text(encoding="utf-8"))
                repo_dir = Path(tempfile.mkdtemp(prefix=f"{name}-repo-", dir=tmp_base)).resolve()
                skill_parent = Path(tempfile.mkdtemp(prefix=f"{name}-skill-", dir=tmp_base)).resolve()
                try:
                    for item in manifest["files"]:
                        dest = repo_dir / item["path"]
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        dest.write_bytes(b"mismatch\n")
                    bad = subprocess.run(
                        [sys.executable, "-B", str(preflight_py), "--repo", str(repo_dir), "--json"],
                        cwd=str(SKILLS_ROOT / name),
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    self.assertEqual(bad.returncode, 1, bad.stdout + bad.stderr)
                    self.assertEqual(json.loads(bad.stdout)["status"], "blocked")

                    skill_copy = skill_parent / name
                    (skill_copy / "scripts").mkdir(parents=True)
                    (skill_copy / "references").mkdir(parents=True)
                    shutil.copy2(preflight_py, skill_copy / "scripts" / "preflight.py")
                    synthetic_files = []
                    for item in manifest["files"]:
                        raw = f"synthetic-{item['path']}\n".encode("utf-8")
                        (repo_dir / item["path"]).write_bytes(raw)
                        synthetic_files.append({
                            "path": item["path"],
                            "size": len(raw),
                            "sha256": hashlib.sha256(raw).hexdigest(),
                            "url": item["url"],
                        })
                    (skill_copy / "references" / "source.json").write_text(
                        json.dumps(dict(manifest, files=synthetic_files), indent=2),
                        encoding="utf-8",
                    )
                    good = subprocess.run(
                        [sys.executable, "-B", str(skill_copy / "scripts" / "preflight.py"), "--repo", str(repo_dir), "--json"],
                        cwd=str(skill_copy),
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
                    good_data = json.loads(good.stdout)
                    self.assertEqual(good_data["status"], "ok")
                    self.assertTrue(good_data["source_checked"])
                    file_checks = [c for c in good_data["checks"] if c["name"].startswith("file:")]
                    self.assertEqual(len(file_checks), len(manifest["files"]))
                    self.assertTrue(all(c["status"] == "match" for c in file_checks))
                finally:
                    shutil.rmtree(repo_dir, ignore_errors=True)
                    shutil.rmtree(skill_parent, ignore_errors=True)

    def test_docs_synced(self) -> None:
        attribution = (REPO_ROOT / "docs" / "attribution.md").read_text(encoding="utf-8")
        on_demand = (REPO_ROOT / "docs" / "on-demand-runtimes.md").read_text(encoding="utf-8")
        setup_doc = (REPO_ROOT / "setup-all-skills-prompt.md").read_text(encoding="utf-8")
        self.assertIn("## Game balance and economy operators", attribution)
        self.assertIn("### Game Balance & Economy Operators (On-Demand)", on_demand)
        self.assertIn("### Game Balance & Economy Operators (On-Demand)", setup_doc)
        for name in BUNDLE_MEMBERS:
            self.assertIn(f"`{name}`", attribution)
            self.assertIn(f"[`{name}`]", on_demand)
            self.assertIn(f"[`{name}`]", setup_doc)
        for cfg in GITHUB_SKILLS.values():
            self.assertIn(cfg["repo"], attribution)
        self.assertIn("machinations.io/selected-models/game-economy", attribution)


if __name__ == "__main__":
    unittest.main()
