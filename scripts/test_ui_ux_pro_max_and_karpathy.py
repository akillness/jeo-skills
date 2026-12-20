#!/usr/bin/env python3
"""Offline packaging, provenance, Karpathy reference, and preflight contract tests for ui-ux-pro-max."""
import hashlib
import json
import os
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

SKILL_NAME = "ui-ux-pro-max"
REPO_NAME = "nextlevelbuilder/ui-ux-pro-max-skill"
COMMIT = "8509e35047841af7ea840330e6b583047bdbb724"
CATEGORY = "web"
SUBCATEGORY = "design"

KARPATHY_REPO = "multica-ai/andrej-karpathy-skills"
KARPATHY_REDIRECT_REPO = "forrestchang/andrej-karpathy-skills"
KARPATHY_COMMIT = "2c606141936f1eeef17fa3043a72095b4765b9c2"
PONYTAIL_COMMIT = "7801d061243d7b753bad0e0b3c057cd250b11755"

HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def parse_frontmatter(text: str) -> tuple[dict, str]:
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    _, fm_raw, body = text.split("---", 2)
    return yaml.safe_load(fm_raw), body


class UiUxProMaxAndKarpathyTest(unittest.TestCase):
    def test_catalog_and_relationship_groups(self):
        manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["skill_count"], len(manifest["skills"]))

        by_name = {s["name"]: s for s in manifest["skills"]}
        self.assertIn(SKILL_NAME, by_name)
        entry = by_name[SKILL_NAME]
        self.assertEqual(entry["category"], CATEGORY)
        self.assertEqual(entry["subcategory"], SUBCATEGORY)
        self.assertEqual(entry["interface"], "hybrid")
        self.assertEqual(entry["path"], f"{SKILL_NAME}/SKILL.md")
        self.assertIn(SKILL_NAME, manifest["categories"][CATEGORY])
        self.assertIn(SKILL_NAME, manifest["subcategories"][CATEGORY][SUBCATEGORY])

        members = manifest["relationship_groups"]["web-design"]["members"]
        self.assertTrue(
            {"web-design", "design-system", "impeccable", SKILL_NAME} <= set(members)
        )
        # Keep ui-design-repositories bundle strictly at its existing 10 operators.
        self.assertEqual(len(manifest["bundles"]["ui-design-repositories"]), 10)
        self.assertNotIn(SKILL_NAME, manifest["bundles"]["ui-design-repositories"])

        for preserved in ("3dviz-pro-max", "impeccable", "design-system", "web-design", "graphify", "codekb", "ponytail"):
            self.assertIn(preserved, by_name)
            self.assertTrue((SKILLS_ROOT / preserved / "SKILL.md").is_file())

        # Understand Anything was explicitly skipped due to graphify/codekb overlap.
        self.assertNotIn("understand-anything", by_name)
        self.assertFalse((SKILLS_ROOT / "understand-anything").exists())

    def test_ui_ux_pro_max_files_and_preflight(self):
        ref_bytes = REFERENCE_PREFLIGHT.read_bytes()
        skill_dir = SKILLS_ROOT / SKILL_NAME
        self.assertTrue(skill_dir.is_dir(), f"Missing directory: {skill_dir}")

        skill_md = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        fm, body = parse_frontmatter(skill_md)
        self.assertEqual(fm["name"], SKILL_NAME)
        self.assertTrue(fm["description"])
        self.assertLess(len(fm["description"]), 1024)
        self.assertNotIn("|", fm["description"])
        self.assertEqual(fm["allowed-tools"], "Read Glob Grep Bash")
        self.assertEqual(fm["license"], "MIT")
        self.assertEqual(fm["metadata"]["source"], f"https://github.com/{REPO_NAME}")
        self.assertEqual(fm["metadata"]["upstream_commit"], COMMIT)
        self.assertTrue(HEX40.match(fm["metadata"]["upstream_commit"]))
        self.assertIn("## When to use this skill", body)
        self.assertIn("## Instructions", body)
        self.assertIn("## References", body)
        for neighbor in ("impeccable", "design-system", "web-design", "3dviz-pro-max"):
            self.assertIn(neighbor, body)

        toon_path = skill_dir / "SKILL.toon"
        self.assertTrue(toon_path.is_file())
        toon_bytes = toon_path.read_bytes()
        self.assertLessEqual(len(toon_bytes), 1536, f"SKILL.toon exceeds 1536B for {SKILL_NAME}")
        self.assertIn(SKILL_NAME, toon_bytes.decode("utf-8"))

        source_json = json.loads((skill_dir / "references" / "source.json").read_text(encoding="utf-8"))
        self.assertEqual(source_json["schema_version"], 1)
        self.assertEqual(source_json["skill"], SKILL_NAME)
        self.assertEqual(source_json["repository"], REPO_NAME)
        self.assertEqual(source_json["commit"], COMMIT)
        self.assertEqual(source_json["license"], "MIT")
        self.assertEqual(len(source_json["files"]), 8)
        for item in source_json["files"]:
            self.assertTrue(item["path"])
            self.assertTrue(HEX64.match(item["sha256"]))
            self.assertGreater(item["size"], 0)
            expected_url = f"https://github.com/{REPO_NAME}/blob/{COMMIT}/{item['path']}"
            self.assertEqual(item["url"], expected_url)
        tool_names = {t["name"] for t in source_json["tools"]}
        self.assertTrue({"python3", "uipro"} <= tool_names)

        upstream_md = (skill_dir / "references" / "upstream.md").read_text(encoding="utf-8")
        self.assertIn(REPO_NAME, upstream_md)
        self.assertIn(COMMIT, upstream_md)

        evals_json = json.loads((skill_dir / "evals" / "evals.json").read_text(encoding="utf-8"))
        self.assertEqual(evals_json["skill_name"], SKILL_NAME)
        self.assertEqual(evals_json["execution_status"], "not-run")
        self.assertGreaterEqual(len(evals_json["evals"]), 4)
        for ev in evals_json["evals"]:
            self.assertTrue(ev["id"])
            self.assertTrue(ev["prompt"])
            self.assertTrue(ev["expected_outcome"])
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
        self.assertEqual(proc.returncode, 0, f"Preflight failed: {proc.stdout} {proc.stderr}")
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["skill"], SKILL_NAME)
        self.assertEqual(payload["status"], "ok")
        self.assertFalse(payload["runtime_verified"])

    def test_synthetic_repo_match_and_mismatch(self):
        """Verify preflight --repo checks selected files using canonical nonsymlink /private/tmp paths."""
        preflight_py = SKILLS_ROOT / SKILL_NAME / "scripts" / "preflight.py"
        manifest = json.loads((SKILLS_ROOT / SKILL_NAME / "references" / "source.json").read_text(encoding="utf-8"))
        files = manifest["files"]

        tmp_base = "/private/tmp" if Path("/private/tmp").is_dir() else tempfile.gettempdir()
        repo_dir = Path(tempfile.mkdtemp(prefix="ui-ux-pro-max-preflight-", dir=tmp_base)).resolve()
        try:
            for item in files:
                dest = repo_dir / item["path"]
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(b"mismatch\n")

            proc_bad = subprocess.run(
                [sys.executable, "-B", str(preflight_py), "--repo", str(repo_dir), "--json"],
                cwd=str(SKILLS_ROOT / SKILL_NAME),
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc_bad.returncode, 1)
            bad_payload = json.loads(proc_bad.stdout)
            self.assertEqual(bad_payload["status"], "blocked")
            self.assertTrue(any(c["status"] == "mismatch" for c in bad_payload["checks"] if c["name"].startswith("file:")))

            skill_parent = Path(tempfile.mkdtemp(prefix="ui-ux-pro-max-skill-", dir=tmp_base)).resolve()
            skill_copy = skill_parent / SKILL_NAME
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

    def test_karpathy_reference_absorption_in_ponytail(self):
        ref_path = SKILLS_ROOT / "ponytail" / "references" / "karpathy-4-principles.md"
        self.assertTrue(ref_path.is_file(), f"Missing reference: {ref_path}")
        ref_text = ref_path.read_text(encoding="utf-8")
        for required in (
            KARPATHY_REPO,
            KARPATHY_REDIRECT_REPO,
            KARPATHY_COMMIT,
            "NOASSERTION",
            "Think Before Coding",
            "Simplicity First",
            "Surgical Changes",
            "Goal-Driven Execution",
            "ponytail",
            "superpowers",
            "agentic-skills",
        ):
            self.assertIn(required, ref_text)

        ponytail_md = (SKILLS_ROOT / "ponytail" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("[references/karpathy-4-principles.md](references/karpathy-4-principles.md)", ponytail_md)
        self.assertIn(PONYTAIL_COMMIT, ponytail_md)

    def test_attribution_and_setup_docs(self):
        attribution = (ROOT / "docs" / "attribution.md").read_text(encoding="utf-8")
        setup_doc = (ROOT / "setup-all-skills-prompt.md").read_text(encoding="utf-8")
        on_demand_doc = (ROOT / "docs" / "on-demand-runtimes.md").read_text(encoding="utf-8")

        self.assertIn("## UI/UX Pro Max design-intelligence operator & Karpathy reference", attribution)
        self.assertIn(f"`{SKILL_NAME}`", attribution)
        self.assertIn(f"https://github.com/{REPO_NAME}/tree/{COMMIT}", attribution)
        self.assertIn(f"https://github.com/{KARPATHY_REPO}/tree/{KARPATHY_COMMIT}", attribution)
        self.assertIn("NOASSERTION", attribution)
        self.assertIn("### UI/UX Pro Max Design-Intelligence Operator (On-Demand)", setup_doc)
        self.assertIn("### UI/UX Pro Max Design-Intelligence Operator (On-Demand)", on_demand_doc)
        self.assertIn(f"[`{SKILL_NAME}`]", setup_doc)
        self.assertIn(f"[`{SKILL_NAME}`]", on_demand_doc)

    def test_router_dry_run_isolated_home(self):
        router = SKILLS_ROOT / "jeo-skill" / "scripts" / "jeo-skill.py"
        with tempfile.TemporaryDirectory(prefix="ui-ux-pro-max-home-") as home:
            proc = subprocess.run(
                [sys.executable, "-B", str(router), "install", SKILL_NAME, "--global", "--dry-run"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=30,
                cwd=ROOT,
                env={
                    "PATH": os.environ.get("PATH", ""),
                    "HOME": home,
                    "JEO_SKILLS_CATALOG": str(SKILLS_ROOT / "skills.json"),
                    "PYTHONDONTWRITEBYTECODE": "1",
                },
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn(f"Selected 1 skill(s): {SKILL_NAME}", proc.stdout)
            self.assertEqual(os.listdir(home), [])


if __name__ == "__main__":
    unittest.main()
