#!/usr/bin/env python3
"""Offline packaging, provenance, and preflight contract tests for agent-creative-and-re-operators + refreshed game-anything."""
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

BUNDLE_NAME = "agent-creative-and-re-operators"
NEW_SKILLS = [
    ("sleepytoken", "erkamyaman/sleepytoken", "ai-agents", "orchestration"),
    ("langcore-live2d-studio", "Misakago/langcore-live2d-studio", "creative-media", "motion"),
    ("gembridge", "mingzi206-gh/GemBridge", "infrastructure", "tooling"),
    ("threejs-cinematic-scenes", "michaelheina/threejs-cinematic-skill-for-agents", "web", "graphics"),
    ("machinas-ugc-studio", "machina-exm/machinas-ugc-studio", "creative-media", "video"),
    ("gggateway", "GoldenglowMeow/GGGateway", "infrastructure", "tooling"),
    ("pixelcore", "xikhar/pixelcore", "game", "sprite-image"),
    ("zword", "sai2fast/zword", "cli-tools", "developer-cli"),
]
REFRESHED_SKILLS = [
    ("game-anything", "HKUDS/Game-Anything", "game", "tooling"),
]

HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def parse_frontmatter(text: str) -> tuple[dict, str]:
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    _, fm_raw, body = text.split("---", 2)
    return yaml.safe_load(fm_raw), body


class AgentCreativeAndReOperatorsTest(unittest.TestCase):
    def test_bundle_and_catalog_metadata(self):
        manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["bundle_count"] if "bundle_count" in manifest else len(manifest["skills"]), manifest["skill_count"])
        self.assertEqual(manifest["skill_count"], len(manifest["skills"]))
        bundle = manifest["bundles"][BUNDLE_NAME]
        self.assertEqual(bundle, [name for name, _, _, _ in NEW_SKILLS])

        by_name = {s["name"]: s for s in manifest["skills"]}
        for name, _, cat, subcat in NEW_SKILLS + REFRESHED_SKILLS:
            self.assertIn(name, by_name)
            entry = by_name[name]
            self.assertEqual(entry["category"], cat)
            self.assertEqual(entry["subcategory"], subcat)
            self.assertIn(name, manifest["categories"][cat])
            self.assertIn(name, manifest["subcategories"][cat][subcat])

        rev_group = manifest["relationship_groups"]["reverse-engineering-tools"]
        self.assertIn("zword", rev_group["members"])

    def test_skill_files_and_contract(self):
        ref_bytes = REFERENCE_PREFLIGHT.read_bytes()

        for is_new, (name, repo, _, _) in (
            [(True, item) for item in NEW_SKILLS] + [(False, item) for item in REFRESHED_SKILLS]
        ):
            skill_dir = SKILLS_ROOT / name
            self.assertTrue(skill_dir.is_dir(), f"Missing directory: {skill_dir}")

            skill_md = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
            fm, body = parse_frontmatter(skill_md)
            self.assertEqual(fm["name"], name)
            self.assertTrue(fm["description"])
            self.assertLess(len(fm["description"]), 1024)
            self.assertEqual(fm["allowed-tools"], "Read Glob Grep Bash")
            self.assertEqual(fm["metadata"]["source"], f"https://github.com/{repo}")
            self.assertTrue(HEX40.match(fm["metadata"]["upstream_commit"]))
            self.assertIn("## When to use this skill", body)
            self.assertIn("## Instructions", body)
            self.assertIn("## References", body)

            toon_path = skill_dir / "SKILL.toon"
            self.assertTrue(toon_path.is_file())
            toon_bytes = toon_path.read_bytes()
            self.assertLessEqual(len(toon_bytes), 1536, f"SKILL.toon exceeds 1536B for {name}")
            self.assertIn(name, toon_bytes.decode("utf-8"))

            source_json = json.loads((skill_dir / "references" / "source.json").read_text(encoding="utf-8"))
            self.assertEqual(source_json["skill"], name)
            self.assertEqual(source_json["repository"], repo)
            self.assertEqual(source_json["commit"], fm["metadata"]["upstream_commit"])
            self.assertGreaterEqual(len(source_json["files"]), 3)
            for f in source_json["files"]:
                self.assertTrue(f["path"])
                self.assertTrue(HEX64.match(f["sha256"]))
                self.assertGreater(f["size"], 0)
                expected_url = f"https://github.com/{repo}/blob/{source_json['commit']}/{f['path']}"
                self.assertEqual(f["url"], expected_url)

            upstream_md = (skill_dir / "references" / "upstream.md").read_text(encoding="utf-8")
            self.assertIn(repo, upstream_md)
            self.assertIn(fm["metadata"]["upstream_commit"], upstream_md)

            evals_json = json.loads((skill_dir / "evals" / "evals.json").read_text(encoding="utf-8"))
            self.assertEqual(evals_json["skill_name"], name)
            self.assertGreaterEqual(len(evals_json["evals"]), 3 if is_new else 2)
            for ev in evals_json["evals"]:
                self.assertTrue(ev["id"])
                self.assertTrue(ev["prompt"])
                self.assertTrue(ev["expected_outcome"])
                self.assertGreaterEqual(len(ev["assertions"]), 2)

            preflight_py = skill_dir / "scripts" / "preflight.py"
            self.assertTrue(preflight_py.is_file())
            self.assertEqual(preflight_py.read_bytes(), ref_bytes)

            cmd = [sys.executable, str(preflight_py), "--json"]
            proc = subprocess.run(cmd, cwd=str(skill_dir), capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, f"Preflight failed for {name}: {proc.stderr}")
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["skill"], name)
            self.assertEqual(payload["status"], "ok")

    def test_synthetic_repo_match_and_mismatch(self):
        """Verify preflight --repo checks selected files using canonical nonsymlink /private/tmp paths."""
        preflight_py = SKILLS_ROOT / "zword" / "scripts" / "preflight.py"
        manifest = json.loads((SKILLS_ROOT / "zword" / "references" / "source.json").read_text(encoding="utf-8"))
        files = manifest["files"]

        tmp_base = "/private/tmp" if Path("/private/tmp").is_dir() else tempfile.gettempdir()
        repo_dir = Path(tempfile.mkdtemp(prefix="zword-preflight-", dir=tmp_base)).resolve()
        try:
            for item in files:
                dest = repo_dir / item["path"]
                dest.parent.mkdir(parents=True, exist_ok=True)
                # Write deterministic placeholder matching exact expected length? No, check mismatch first,
                # then test actual hash verification by matching a single file via temp skill or checking mismatch exit 1.
                dest.write_bytes(b"placeholder\n")

            proc_bad = subprocess.run(
                [sys.executable, str(preflight_py), "--repo", str(repo_dir), "--json"],
                cwd=str(SKILLS_ROOT / "zword"),
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc_bad.returncode, 1)
            bad_payload = json.loads(proc_bad.stdout)
            self.assertEqual(bad_payload["status"], "blocked")
            self.assertTrue(any(c["status"] == "mismatch" for c in bad_payload["checks"] if c["name"].startswith("file:")))

            # Build an isolated skill copy named "zword" whose source.json hashes match the synthetic files to test match exit 0.
            skill_parent = Path(tempfile.mkdtemp(prefix="zword-skill-parent-", dir=tmp_base)).resolve()
            skill_copy = skill_parent / "zword"
            try:
                for sub in ("scripts", "references"):
                    (skill_copy / sub).mkdir(parents=True, exist_ok=True)
                shutil.copy2(preflight_py, skill_copy / "scripts" / "preflight.py")
                synthetic_files = []
                for item in files:
                    raw = f"synthetic-{item['path']}\n".encode("utf-8")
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
                    [sys.executable, str(skill_copy / "scripts" / "preflight.py"), "--repo", str(repo_dir), "--json"],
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

    def test_attribution_and_setup_docs(self):
        attribution = (ROOT / "docs" / "attribution.md").read_text(encoding="utf-8")
        setup_doc = (ROOT / "setup-all-skills-prompt.md").read_text(encoding="utf-8")
        on_demand_doc = (ROOT / "docs" / "on-demand-runtimes.md").read_text(encoding="utf-8")

        self.assertIn("## Agent, creative media, gateway, and reverse-engineering operators", attribution)
        self.assertIn(BUNDLE_NAME, attribution)
        self.assertIn("### Agent, Creative Media, Gateway & Reverse-Engineering Operators (On-Demand)", setup_doc)
        self.assertIn("### Agent, Creative Media, Gateway & Reverse-Engineering Operators (On-Demand)", on_demand_doc)
        self.assertIn(BUNDLE_NAME, setup_doc)
        self.assertIn(BUNDLE_NAME, on_demand_doc)

        for name, repo, _, _ in NEW_SKILLS:
            source_json = json.loads((SKILLS_ROOT / name / "references" / "source.json").read_text(encoding="utf-8"))
            self.assertIn(f"`{name}`", attribution)
            self.assertIn(repo, attribution)
            self.assertIn(f"https://github.com/{repo}/tree/{source_json['commit']}", attribution)
            self.assertIn(f"[`{name}`]", setup_doc)
            self.assertIn(repo, setup_doc)
            self.assertIn(f"[`{name}`]", on_demand_doc)
            self.assertIn(repo, on_demand_doc)


if __name__ == "__main__":
    unittest.main()
