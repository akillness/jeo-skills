#!/usr/bin/env python3
"""Offline packaging, provenance, and preflight contract tests for alma and lokospace."""
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = ROOT / ".agent-skills"
REFERENCE_PREFLIGHT = SKILLS_ROOT / "beads" / "scripts" / "preflight.py"

HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")

SKILLS = {
    "alma": {
        "repo": "yetone/alma",
        "category": "utilities",
        "subcategory": "workspace",
        "commit": "ffd0e5582181b2c25b0d8188d705ff0a19fac1bd",
        "license": "MIT",
        "tools": {"node", "pnpm", "go", "git", "herdr", "wrangler"},
        "file_count": 12,
    },
    "lokospace": {
        "repo": "xingrui7878-crypto/LokoSpace-AI-Desktop",
        "category": "ai-agents",
        "subcategory": "orchestration",
        "commit": "46dc68ce6575986cedfb0352192add4506f276a1",
        "license": "MIT",
        "tools": {"node", "npm", "git"},
        "file_count": 12,
    },
}

REJECTED_REPOS = [
    "uncensored-ai-photo-video-generators",
    "ai-pentest",
    "deepseek-pojia",
    "AI-Image-Video-Generator",
    "PawMuse",
    "ai-model-access-guide",
    "awesome-geo-benchmarks",
    "fuckAIGC",
]


def parse_frontmatter(text: str) -> tuple[dict, str]:
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    _, fm_raw, body = text.split("---", 2)
    return yaml.safe_load(fm_raw), body


class Trending10SecurityFilteredSkillsTest(unittest.TestCase):
    def test_catalog_bundle_and_relationship_groups(self):
        manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["skill_count"], len(manifest["skills"]))
        self.assertGreaterEqual(manifest["skill_count"], 627)

        by_name = {s["name"]: s for s in manifest["skills"]}
        retired = manifest.get("retired_skills", [])

        for name, spec in SKILLS.items():
            self.assertIn(name, by_name)
            entry = by_name[name]
            self.assertEqual(entry["category"], spec["category"])
            self.assertEqual(entry["subcategory"], spec["subcategory"])
            self.assertEqual(entry["interface"], "hybrid")
            self.assertIn(name, manifest["categories"][spec["category"]])
            self.assertIn(name, manifest["subcategories"][spec["category"]][spec["subcategory"]])
            self.assertFalse(any(name in str(r) for r in retired))

        self.assertEqual(
            manifest["bundles"]["trending-10-security-filtered-operators"],
            ["alma", "lokospace"],
        )
        cwo = manifest["relationship_groups"]["coding-agent-worktree-orchestrators"]["members"]
        self.assertTrue({"alma", "herdr", "orca"} <= set(cwo))

        madw = manifest["relationship_groups"]["multi-agent-desktop-workspaces"]["members"]
        self.assertTrue(
            {"alma", "lokospace", "herdr", "orca", "openbot", "openmausbot", "happy"}
            <= set(madw)
        )

    def test_skill_files_and_preflight_contracts(self):
        ref_bytes = REFERENCE_PREFLIGHT.read_bytes()

        for name, spec in SKILLS.items():
            with self.subTest(skill=name):
                skill_dir = SKILLS_ROOT / name
                self.assertTrue(skill_dir.is_dir(), f"Missing directory: {skill_dir}")

                skill_md = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
                fm, body = parse_frontmatter(skill_md)
                self.assertEqual(fm["name"], name)
                for forbidden in ("category", "subcategory", "tags", "relationships"):
                    self.assertNotIn(forbidden, fm)
                desc = " ".join(str(fm["description"]).split())
                self.assertTrue(desc)
                self.assertLessEqual(len(desc), 1024)
                self.assertNotIn("|", desc)
                self.assertEqual(fm["allowed-tools"], "Read Glob Grep Bash")
                self.assertEqual(fm["license"], spec["license"])
                self.assertEqual(fm["metadata"]["source"], f"https://github.com/{spec['repo']}")
                self.assertEqual(fm["metadata"]["upstream_commit"], spec["commit"])
                self.assertTrue(HEX40.match(fm["metadata"]["upstream_commit"]))
                for section in (
                    "## When to use this skill",
                    "## Instructions",
                    "## Examples",
                    "## Best practices",
                    "## References",
                ):
                    self.assertIn(section, body)

                toon_path = skill_dir / "SKILL.toon"
                self.assertTrue(toon_path.is_file())
                toon_bytes = toon_path.read_bytes()
                self.assertLessEqual(len(toon_bytes), 1536, f"SKILL.toon exceeds 1536B for {name}")
                self.assertIn(name, toon_bytes.decode("utf-8"))

                source_json = json.loads((skill_dir / "references" / "source.json").read_text(encoding="utf-8"))
                self.assertEqual(source_json["schema_version"], 1)
                self.assertEqual(source_json["skill"], name)
                self.assertEqual(source_json["repository"], spec["repo"])
                self.assertEqual(source_json["commit"], spec["commit"])
                self.assertEqual(source_json["license"], spec["license"])
                self.assertEqual(len(source_json["files"]), spec["file_count"])
                for f in source_json["files"]:
                    self.assertTrue(f["path"])
                    self.assertTrue(HEX64.match(f["sha256"]))
                    self.assertGreater(f["size"], 0)
                    expected_url = f"https://github.com/{spec['repo']}/blob/{spec['commit']}/{f['path']}"
                    self.assertEqual(f["url"], expected_url)

                tool_names = {t["name"] for t in source_json["tools"]}
                self.assertTrue(spec["tools"] <= tool_names)

                upstream_md = (skill_dir / "references" / "upstream.md").read_text(encoding="utf-8")
                self.assertIn(spec["repo"], upstream_md)
                self.assertIn(spec["commit"], upstream_md)
                self.assertIn(spec["license"], upstream_md)

                evals_json = json.loads((skill_dir / "evals" / "evals.json").read_text(encoding="utf-8"))
                self.assertEqual(evals_json["skill_name"], name)
                self.assertGreaterEqual(len(evals_json["evals"]), 4)
                for ev in evals_json["evals"]:
                    self.assertTrue(ev["id"])
                    self.assertTrue(ev["prompt"])
                    self.assertTrue(ev["expected_output"])
                    self.assertGreaterEqual(len(ev["assertions"]), 2)

                preflight_py = skill_dir / "scripts" / "preflight.py"
                self.assertTrue(preflight_py.is_file())
                self.assertEqual(preflight_py.read_bytes(), ref_bytes)

                proc = subprocess.run(
                    [sys.executable, "-B", str(preflight_py), "--json"],
                    cwd=str(skill_dir),
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(proc.returncode, 0, f"Preflight failed for {name}: {proc.stdout} {proc.stderr}")
                payload = json.loads(proc.stdout)
                self.assertEqual(payload["skill"], name)
                self.assertEqual(payload["status"], "ok")
                self.assertFalse(payload["runtime_verified"])
                checked_tools = {c["name"] for c in payload["checks"] if c["name"].startswith("tool:")}
                for tool in spec["tools"]:
                    self.assertIn(f"tool:{tool}", checked_tools)

    def test_synthetic_repo_match_and_mismatch(self):
        tmp_base = "/private/tmp" if Path("/private/tmp").is_dir() else tempfile.gettempdir()
        for name in SKILLS:
            with self.subTest(skill=name):
                preflight_py = SKILLS_ROOT / name / "scripts" / "preflight.py"
                manifest = json.loads((SKILLS_ROOT / name / "references" / "source.json").read_text(encoding="utf-8"))
                files = manifest["files"]
                repo_dir = Path(tempfile.mkdtemp(prefix=f"{name}-preflight-", dir=tmp_base)).resolve()
                try:
                    for item in files:
                        dest = repo_dir / item["path"]
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        dest.write_bytes(b"mismatch\n")

                    proc_bad = subprocess.run(
                        [sys.executable, "-B", str(preflight_py), "--repo", str(repo_dir), "--json"],
                        cwd=str(SKILLS_ROOT / name),
                        capture_output=True,
                        text=True,
                    )
                    self.assertEqual(proc_bad.returncode, 1)
                    bad_payload = json.loads(proc_bad.stdout)
                    self.assertEqual(bad_payload["status"], "blocked")
                    self.assertTrue(
                        any(c["status"] == "mismatch" for c in bad_payload["checks"] if c["name"].startswith("file:"))
                    )

                    skill_parent = Path(tempfile.mkdtemp(prefix=f"{name}-skill-parent-", dir=tmp_base)).resolve()
                    skill_copy = skill_parent / name
                    try:
                        for sub in ("scripts", "references"):
                            (skill_copy / sub).mkdir(parents=True, exist_ok=True)
                        shutil.copy2(preflight_py, skill_copy / "scripts" / "preflight.py")
                        synthetic_files = []
                        for item in files:
                            raw = f"synthetic-{name}-{item['path']}\n".encode("utf-8")
                            (repo_dir / item["path"]).write_bytes(raw)
                            synthetic_files.append({
                                "path": item["path"],
                                "size": len(raw),
                                "sha256": hashlib.sha256(raw).hexdigest(),
                                "url": item["url"],
                            })
                        synthetic_manifest = dict(manifest, files=synthetic_files)
                        (skill_copy / "references" / "source.json").write_text(
                            json.dumps(synthetic_manifest, indent=2), encoding="utf-8"
                        )
                        proc_ok = subprocess.run(
                            [sys.executable, "-B", str(skill_copy / "scripts" / "preflight.py"), "--repo", str(repo_dir), "--json"],
                            cwd=str(skill_copy),
                            capture_output=True,
                            text=True,
                        )
                        self.assertEqual(proc_ok.returncode, 0, proc_ok.stdout + proc_ok.stderr)
                        ok_payload = json.loads(proc_ok.stdout)
                        self.assertEqual(ok_payload["status"], "ok")
                        self.assertTrue(ok_payload["source_checked"])
                        file_checks = [c for c in ok_payload["checks"] if c["name"].startswith("file:")]
                        self.assertEqual(len(file_checks), len(files))
                        self.assertTrue(all(c["status"] == "match" for c in file_checks))
                    finally:
                        shutil.rmtree(skill_parent, ignore_errors=True)
                finally:
                    shutil.rmtree(repo_dir, ignore_errors=True)

    def test_attribution_setup_docs_and_boundaries(self):
        attribution = (ROOT / "docs" / "attribution.md").read_text(encoding="utf-8")
        setup_doc = (ROOT / "setup-all-skills-prompt.md").read_text(encoding="utf-8")
        on_demand_doc = (ROOT / "docs" / "on-demand-runtimes.md").read_text(encoding="utf-8")

        self.assertIn("## Trending 10 security-filtered operators (`alma`, `lokospace`)", attribution)
        self.assertIn("### Trending 10 Security-Filtered Operators (`alma`, `lokospace` — On-Demand)", setup_doc)
        self.assertIn("### Trending 10 Security-Filtered Operators (`alma`, `lokospace` — On-Demand)", on_demand_doc)
        for name, spec in SKILLS.items():
            self.assertIn(f"`{name}`", attribution)
            self.assertIn(f"https://github.com/{spec['repo']}/tree/{spec['commit']}", attribution)
            self.assertIn(f"[`{name}`](.agent-skills/{name}/SKILL.md)", setup_doc)
            self.assertIn(f"[`{name}`](../.agent-skills/{name}/SKILL.md)", on_demand_doc)
            self.assertIn(spec["repo"], setup_doc)
            self.assertIn(spec["repo"], on_demand_doc)
            self.assertIn(spec["commit"], setup_doc)
            self.assertIn(spec["commit"], on_demand_doc)
        for rej in REJECTED_REPOS:
            self.assertIn(rej, attribution)
        self.assertIn("AGPL-3.0-or-later", (SKILLS_ROOT / "alma" / "SKILL.md").read_text(encoding="utf-8"))
        self.assertIn("mcp.sheverai.com", (SKILLS_ROOT / "lokospace" / "SKILL.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
