#!/usr/bin/env python3
"""Offline contract checks for ontology-stack-operators (ontology-anything, ontology-playground, unity-ontology)."""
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

SIX_STACK_SKILLS = [
    "auto-ontology",
    "ontology-anything",
    "ontology-playground",
    "helix-foundry",
    "unity-ontology",
    "open-ontologies",
]

NEW_SKILLS = {
    "ontology-anything": {
        "repo": "gogoymh/ontology-anything",
        "branch": "main",
        "commit": "70ed464b4562df8495e65836a2cafdcfa81c1747",
        "license": "Apache-2.0",
        "category": "web",
        "subcategory": "data",
        "caveat_token": "0.0.0.0:8080",
    },
    "ontology-playground": {
        "repo": "microsoft/Ontology-Playground",
        "branch": "main",
        "commit": "7bf7acb427424ce68f917fa26f484fb06ca42051",
        "license": "MIT",
        "category": "web",
        "subcategory": "data",
        "caveat_token": "Turtle input is not supported",
    },
    "unity-ontology": {
        "repo": "unitycatalog/unitycatalog",
        "branch": "ontology",
        "commit": "b71d00c6a4ce56a24d05c8c3d056de25d1f749cf",
        "license": "Apache-2.0",
        "category": "infrastructure",
        "subcategory": "cloud-data",
        "caveat_token": "Authorization is OFF by default",
    },
}


def parse_frontmatter(text: str) -> tuple[dict, str]:
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    _, fm_raw, body = text.split("---", 2)
    return yaml.safe_load(fm_raw), body


class OntologyStackOperatorsTests(unittest.TestCase):
    def test_manifest_bundle_relationships_and_existing_untouched(self) -> None:
        manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["skill_count"], len(manifest["skills"]))
        self.assertGreaterEqual(manifest["skill_count"], 607)

        by_name = {s["name"]: s for s in manifest["skills"]}
        for skill in SIX_STACK_SKILLS:
            self.assertIn(skill, by_name)

        self.assertEqual(manifest["bundles"]["ontology-stack-operators"], SIX_STACK_SKILLS)
        lifecycle = manifest["relationship_groups"]["ontology-six-stage-lifecycle"]
        self.assertEqual(lifecycle["mode"], "adjacent")
        self.assertEqual(lifecycle["members"], SIX_STACK_SKILLS)

        ocg = manifest["relationship_groups"]["ontology-and-code-graphs"]["members"]
        for name, cfg in NEW_SKILLS.items():
            self.assertIn(name, ocg)
            self.assertEqual(by_name[name]["category"], cfg["category"])
            self.assertEqual(by_name[name]["subcategory"], cfg["subcategory"])
            self.assertIn(name, manifest["categories"][cfg["category"]])
            self.assertIn(name, manifest["subcategories"][cfg["category"]][cfg["subcategory"]])

        # Preserve rdf-archives-and-single-file-stores pinned by test_rete_skill.py
        self.assertEqual(
            manifest["relationship_groups"]["rdf-archives-and-single-file-stores"]["members"],
            ["rete", "open-ontologies", "pmtiles"],
        )

    def test_new_skills_structure_toon_source_pins_and_caveats(self) -> None:
        ref_bytes = REFERENCE_PREFLIGHT.read_bytes()
        for name, cfg in NEW_SKILLS.items():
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
                self.assertLessEqual(len(" ".join(str(fm["description"]).split())), 1024)
                self.assertEqual(fm["allowed-tools"], "Read Glob Grep Bash")
                self.assertEqual(fm["license"], cfg["license"])
                self.assertEqual(fm["metadata"]["source"], f"https://github.com/{cfg['repo']}")
                self.assertEqual(fm["metadata"]["upstream_commit"], cfg["commit"])
                if name == "unity-ontology":
                    self.assertEqual(fm["metadata"]["upstream_branch"], "ontology")
                for section in (
                    "## When to use this skill",
                    "## Instructions",
                    "## Examples",
                    "## Best practices",
                    "## References",
                ):
                    self.assertIn(section, body)
                for sibling in SIX_STACK_SKILLS:
                    self.assertIn(sibling, body)
                self.assertIn(cfg["caveat_token"], body)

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
                self.assertGreaterEqual(len(src["files"]), 5)
                for item in src["files"]:
                    self.assertTrue(HEX64.match(item["sha256"]))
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

    def test_preflight_offline_and_synthetic_repo_match_mismatch(self) -> None:
        tmp_base = "/private/tmp" if Path("/private/tmp").is_dir() else tempfile.gettempdir()
        for name in NEW_SKILLS:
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
        self.assertIn("## Ontology stack operators", attribution)
        self.assertIn("### Ontology Stack Operators (On-Demand)", on_demand)
        self.assertIn("### Ontology Stack Operators (On-Demand)", setup_doc)
        for name, cfg in NEW_SKILLS.items():
            self.assertIn(f"`{name}`", attribution)
            self.assertIn(cfg["repo"], attribution)
            self.assertIn(f"[`{name}`]", on_demand)
            self.assertIn(f"[`{name}`]", setup_doc)


if __name__ == "__main__":
    unittest.main()
