#!/usr/bin/env python3
"""Offline packaging, provenance, and preflight contract tests for skylos."""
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

SKILL_NAME = "skylos"
REPO_NAME = "duriantaco/skylos"
RELEASE_TAG = "v5.14.0"
CATEGORY = "engineering"
SUBCATEGORY = "code-quality"
PINNED_COMMIT = "8cbb86e0b57f28d9bc816b64a18d501089c6f01c"
REQUIRED_TOOLS = {"skylos", "python3", "pip", "uv", "git", "docker", "go", "trivy"}

HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
PIPE_TO_SHELL_RE = re.compile(
    r"(?:(?:curl|wget)[^\n|]{0,200}\|\s*(?:ba|z|da|k)?sh\b|(?:irm|iwr)[^\n|]{0,200}\|\s*iex\b)",
    re.I,
)
PERSONAL_PATH_RE = re.compile(
    r"(?:/Users/|/home/|@gmail\.com|ghp_[A-Za-z0-9]{16,}|sk-[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16})"
)


def parse_frontmatter(text: str) -> tuple[dict, str]:
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    _, fm_raw, body = text.split("---", 2)
    return yaml.safe_load(fm_raw), body


class SkylosSkillTest(unittest.TestCase):
    def test_catalog_and_relationship_groups(self):
        manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["skill_count"], len(manifest["skills"]))
        self.assertGreaterEqual(manifest["skill_count"], 638)

        by_name = {s["name"]: s for s in manifest["skills"]}
        self.assertIn(SKILL_NAME, by_name)
        entry = by_name[SKILL_NAME]
        self.assertEqual(entry["category"], CATEGORY)
        self.assertEqual(entry["subcategory"], SUBCATEGORY)
        self.assertEqual(entry["interface"], "hybrid")
        self.assertEqual(entry["path"], f"{SKILL_NAME}/SKILL.md")
        self.assertIn(SKILL_NAME, manifest["categories"][CATEGORY])
        self.assertIn(SKILL_NAME, manifest["subcategories"][CATEGORY][SUBCATEGORY])

        retired = manifest.get("retired_skills", {})
        self.assertFalse(any(SKILL_NAME == str(k) for k in retired))

        pr_group = manifest["relationship_groups"]["coding-agent-pr-gates"]
        self.assertEqual(pr_group["mode"], "adjacent")
        self.assertTrue(
            {
                SKILL_NAME,
                "code-review",
                "open-code-review",
                "safe-anything",
                "security-audit-skill",
                "promptfoo",
            }
            <= set(pr_group["members"])
        )

        vti_group = manifest["relationship_groups"]["vulnerability-and-threat-intel"]
        self.assertIn(SKILL_NAME, vti_group["members"])

    def test_skill_files_and_contract(self):
        ref_bytes = REFERENCE_PREFLIGHT.read_bytes()
        skill_dir = SKILLS_ROOT / SKILL_NAME
        self.assertTrue(skill_dir.is_dir(), f"Missing directory: {skill_dir}")

        skill_md = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        self.assertIsNone(
            PIPE_TO_SHELL_RE.search(skill_md),
            "SKILL.md must not include a literal curl/wget pipe-to-shell or irm/iwr | iex snippet",
        )
        self.assertIsNone(
            PERSONAL_PATH_RE.search(skill_md),
            "SKILL.md must not contain personal paths, emails, or credential literals",
        )
        fm, body = parse_frontmatter(skill_md)
        self.assertEqual(fm["name"], SKILL_NAME)
        for forbidden in ("category", "subcategory", "tags", "relationships"):
            self.assertNotIn(forbidden, fm)
        desc = " ".join(str(fm["description"]).split())
        self.assertTrue(desc)
        self.assertLessEqual(len(desc), 1024)
        self.assertNotIn("|", desc)
        self.assertEqual(fm["allowed-tools"], "Read Glob Grep Bash")
        self.assertEqual(fm["license"], "Apache-2.0")
        self.assertEqual(fm["metadata"]["source"], f"https://github.com/{REPO_NAME}")
        self.assertEqual(fm["metadata"]["upstream_commit"], PINNED_COMMIT)
        self.assertEqual(fm["metadata"]["release_tag"], RELEASE_TAG)
        self.assertTrue(HEX40.match(fm["metadata"]["upstream_commit"]))
        for section in (
            "## When to use this skill",
            "## Instructions",
            "## Examples",
            "## Best practices",
            "## References",
        ):
            self.assertIn(section, body)

        manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        manifest_entry = next(s for s in manifest["skills"] if s["name"] == SKILL_NAME)
        self.assertEqual(manifest_entry["description"], desc)

        toon_path = skill_dir / "SKILL.toon"
        self.assertTrue(toon_path.is_file())
        toon_bytes = toon_path.read_bytes()
        self.assertLessEqual(len(toon_bytes), 1536, f"SKILL.toon exceeds 1536B for {SKILL_NAME}")
        toon_text = toon_bytes.decode("utf-8")
        self.assertIn(SKILL_NAME, toon_text)
        self.assertIn(f"Pinned upstream commit {PINNED_COMMIT}", toon_text)

        source_json = json.loads((skill_dir / "references" / "source.json").read_text(encoding="utf-8"))
        self.assertEqual(source_json["schema_version"], 1)
        self.assertEqual(source_json["skill"], SKILL_NAME)
        self.assertEqual(source_json["repository"], REPO_NAME)
        self.assertEqual(source_json["release_tag"], RELEASE_TAG)
        self.assertEqual(source_json["commit"], PINNED_COMMIT)
        self.assertEqual(source_json["license"], "Apache-2.0")
        self.assertEqual(len(source_json["files"]), 12)
        for f in source_json["files"]:
            self.assertTrue(f["path"])
            self.assertTrue(HEX64.match(f["sha256"]))
            self.assertGreater(f["size"], 0)
            expected_url = f"https://github.com/{REPO_NAME}/blob/{PINNED_COMMIT}/{f['path']}"
            self.assertEqual(f["url"], expected_url)

        tool_names = {t["name"] for t in source_json["tools"]}
        self.assertTrue(REQUIRED_TOOLS <= tool_names)

        upstream_md = (skill_dir / "references" / "upstream.md").read_text(encoding="utf-8")
        self.assertIsNone(
            PERSONAL_PATH_RE.search(upstream_md),
            "references/upstream.md must not contain personal paths, emails, or credential literals",
        )
        for token in (
            REPO_NAME,
            RELEASE_TAG,
            PINNED_COMMIT,
            "Apache-2.0",
            "skylos done",
            "skylos verify",
            "skylos defend",
            "skylos cicd init",
            ".skylos.toml",
            "skylos.toml",
            "pyproject.toml",
            "SKYLOS_API_KEY",
            "SKYLOS_NO_TELEMETRY=1",
            "skylos[dart]",
            "skylos[postgres]",
        ):
            self.assertIn(token, upstream_md)

        evals_json = json.loads((skill_dir / "evals" / "evals.json").read_text(encoding="utf-8"))
        self.assertEqual(evals_json["skill_name"], SKILL_NAME)
        self.assertGreaterEqual(len(evals_json["evals"]), 6)
        for ev in evals_json["evals"]:
            self.assertTrue(ev["id"])
            self.assertTrue(ev["prompt"])
            self.assertTrue(ev["expected_output"])
            self.assertGreaterEqual(len(ev["assertions"]), 3)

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
        checked_tools = {c["name"] for c in payload["checks"] if c["name"].startswith("tool:")}
        for tool in REQUIRED_TOOLS:
            self.assertIn(f"tool:{tool}", checked_tools)

    def test_synthetic_repo_match_and_mismatch(self):
        """Verify preflight --repo checks selected files using canonical nonsymlink /private/tmp paths."""
        preflight_py = SKILLS_ROOT / SKILL_NAME / "scripts" / "preflight.py"
        manifest = json.loads((SKILLS_ROOT / SKILL_NAME / "references" / "source.json").read_text(encoding="utf-8"))
        files = manifest["files"]

        tmp_base = "/private/tmp" if Path("/private/tmp").is_dir() else tempfile.gettempdir()
        repo_dir = Path(tempfile.mkdtemp(prefix="skylos-preflight-", dir=tmp_base)).resolve()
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
            self.assertTrue(
                any(c["status"] == "mismatch" for c in bad_payload["checks"] if c["name"].startswith("file:"))
            )

            skill_parent = Path(tempfile.mkdtemp(prefix="skylos-skill-parent-", dir=tmp_base)).resolve()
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

    def test_attribution_and_setup_docs(self):
        attribution = (ROOT / "docs" / "attribution.md").read_text(encoding="utf-8")
        setup_doc = (ROOT / "setup-all-skills-prompt.md").read_text(encoding="utf-8")
        on_demand_doc = (ROOT / "docs" / "on-demand-runtimes.md").read_text(encoding="utf-8")

        self.assertIn("## Skylos coding-agent PR gate, SAST, and dead-code operator", attribution)
        self.assertIn(f"`{SKILL_NAME}`", attribution)
        self.assertIn(f"https://github.com/{REPO_NAME}/tree/{PINNED_COMMIT}", attribution)
        self.assertIn("### Skylos Coding-Agent PR Gate, SAST & Dead-Code Operator (On-Demand)", setup_doc)
        self.assertIn("### Skylos Coding-Agent PR Gate, SAST & Dead-Code Operator (On-Demand)", on_demand_doc)
        self.assertIn(f"[`{SKILL_NAME}`](.agent-skills/skylos/SKILL.md)", setup_doc)
        self.assertIn(f"[`{SKILL_NAME}`](../.agent-skills/skylos/SKILL.md)", on_demand_doc)
        self.assertIn(REPO_NAME, setup_doc)
        self.assertIn(REPO_NAME, on_demand_doc)
        self.assertIn(PINNED_COMMIT, setup_doc)
        self.assertIn(PINNED_COMMIT, on_demand_doc)


if __name__ == "__main__":
    unittest.main()
