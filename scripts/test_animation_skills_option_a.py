#!/usr/bin/env python3
"""Offline packaging, provenance, reference enrichment, and preflight contract tests for Option A animation skills."""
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

NEW_SKILLS = [
    {
        "name": "remotion-best-practices",
        "repo": "remotion-dev/skills",
        "commit": "5aa7ec5dea3e3f8dcb97345393b05a4f43648e1a",
        "license": "NOASSERTION",
        "category": "creative-media",
        "subcategory": "video",
        "file_count": 9,
    },
    {
        "name": "manim",
        "repo": "ManimCommunity/manim",
        "commit": "637c86fd63af247eee6adde55fb9280a8e2ac422",
        "license": "MIT",
        "category": "creative-media",
        "subcategory": "motion",
        "file_count": 6,
    },
    {
        "name": "motion-canvas",
        "repo": "motion-canvas/motion-canvas",
        "commit": "7b91435c301d530351dcf5ebb91dd139c002e405",
        "license": "MIT",
        "category": "creative-media",
        "subcategory": "motion",
        "file_count": 7,
    },
]

ENRICHMENT_FILES = [
    (
        SKILLS_ROOT / "motion-primitives" / "references" / "web-animation-libraries.md",
        [
            ("https://github.com/motiondivision/motion", "95c12c662dafdc03a923567d930a132b33e585f4"),
            ("https://github.com/juliangarnier/anime", "271ec6787976305647d63cb4d406a8b3ca4fe447"),
            ("https://github.com/airbnb/lottie-web", "bede03d25d232826e0c9dca1733d542d8a7754fb"),
            ("https://github.com/CreateJS/TweenJS", "6df2b9ce7e68d3d824cc490b67cab2bc3204810a"),
            ("https://github.com/jeremyckahn/shifty", "cfef1157a8f9278e7ca4d4e5723c53faad8ed31e"),
            ("https://github.com/franciscop/ola", "b269059c570405421acfcc55c84b3347cbeb0674"),
        ],
    ),
    (
        SKILLS_ROOT / "threejs-fundamentals" / "references" / "web-2d-3d-renderers.md",
        [
            ("https://github.com/jonobr1/two.js", "47dc4f43974fc439a5f74bb800362a17bd5779e4"),
            ("https://github.com/konvajs/konva", "46b890fea10a92e3d91a51bba346d7b35cc5580c"),
            ("https://github.com/lume/lume", "6336e365f1c02af6316017bcd6d7f79bd2efe13b"),
        ],
    ),
    (
        SKILLS_ROOT / "video-production" / "references" / "gif-encoding-gifenc.md",
        [
            ("https://github.com/mattdesl/gifenc", "27db5b982dba701ca440b55ea36fad3999040973"),
        ],
    ),
]

SKILL_REFERENCE_POINTERS = [
    (SKILLS_ROOT / "motion-primitives" / "SKILL.md", "references/web-animation-libraries.md"),
    (SKILLS_ROOT / "optimize-web-animations" / "SKILL.md", "../motion-primitives/references/web-animation-libraries.md"),
    (SKILLS_ROOT / "threejs-fundamentals" / "SKILL.md", "references/web-2d-3d-renderers.md"),
    (SKILLS_ROOT / "game-vfx" / "SKILL.md", "../threejs-fundamentals/references/web-2d-3d-renderers.md"),
    (SKILLS_ROOT / "video-production" / "SKILL.md", "references/gif-encoding-gifenc.md"),
]


def parse_frontmatter(text: str) -> tuple[dict, str]:
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    _, fm_raw, body = text.split("---", 2)
    return yaml.safe_load(fm_raw), body


class AnimationSkillsOptionATest(unittest.TestCase):
    def test_catalog_bundle_groups_and_affectui(self):
        manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["skill_count"], len(manifest["skills"]))
        by_name = {s["name"]: s for s in manifest["skills"]}

        self.assertIn("affectui", by_name)
        self.assertTrue((SKILLS_ROOT / "affectui" / "SKILL.md").is_file())
        self.assertEqual(manifest["retired_skills"]["remotion-video-production"]["replacement"], "video-production")

        expected_names = {s["name"] for s in NEW_SKILLS}
        self.assertEqual(set(manifest["bundles"]["programmatic-animation-video-operators"]), expected_names)
        self.assertTrue(expected_names <= set(manifest["relationship_groups"]["video-production"]["members"]))
        self.assertEqual(set(manifest["relationship_groups"]["programmatic-animation-engines"]["members"]), expected_names)

        for spec in NEW_SKILLS:
            name = spec["name"]
            self.assertIn(name, by_name)
            entry = by_name[name]
            self.assertEqual(entry["category"], spec["category"])
            self.assertEqual(entry["subcategory"], spec["subcategory"])
            self.assertEqual(entry["interface"], "cli")
            self.assertIn(name, manifest["categories"][spec["category"]])
            self.assertIn(name, manifest["subcategories"][spec["category"]][spec["subcategory"]])

    def test_new_skills_files_and_preflight(self):
        ref_bytes = REFERENCE_PREFLIGHT.read_bytes()
        for spec in NEW_SKILLS:
            with self.subTest(skill=spec["name"]):
                skill_dir = SKILLS_ROOT / spec["name"]
                self.assertTrue(skill_dir.is_dir())

                fm, body = parse_frontmatter((skill_dir / "SKILL.md").read_text(encoding="utf-8"))
                self.assertEqual(fm["name"], spec["name"])
                self.assertTrue(fm["description"])
                self.assertLess(len(fm["description"]), 1024)
                self.assertEqual(fm["allowed-tools"], "Read Glob Grep Bash")
                self.assertEqual(fm["license"], spec["license"])
                self.assertEqual(fm["metadata"]["source"], f"https://github.com/{spec['repo']}")
                self.assertEqual(fm["metadata"]["upstream_commit"], spec["commit"])
                self.assertTrue(HEX40.match(fm["metadata"]["upstream_commit"]))
                self.assertIn("## When to use this skill", body)
                self.assertIn("## Instructions", body)
                self.assertIn("## References", body)

                toon_bytes = (skill_dir / "SKILL.toon").read_bytes()
                self.assertLessEqual(len(toon_bytes), 1536)
                self.assertIn(spec["name"], toon_bytes.decode("utf-8"))

                source_json = json.loads((skill_dir / "references" / "source.json").read_text(encoding="utf-8"))
                self.assertEqual(source_json["schema_version"], 1)
                self.assertEqual(source_json["skill"], spec["name"])
                self.assertEqual(source_json["repository"], spec["repo"])
                self.assertEqual(source_json["commit"], spec["commit"])
                self.assertEqual(source_json["license"], spec["license"])
                if spec["name"] == "remotion-best-practices":
                    self.assertIn("Remotion License", source_json.get("license_note", ""))
                    self.assertIn("Remotion License", body)
                self.assertEqual(len(source_json["files"]), spec["file_count"])
                for item in source_json["files"]:
                    self.assertTrue(item["path"])
                    self.assertTrue(HEX64.match(item["sha256"]))
                    self.assertGreater(item["size"], 0)
                    expected_url = f"https://github.com/{spec['repo']}/blob/{spec['commit']}/{item['path']}"
                    self.assertEqual(item["url"], expected_url)

                upstream_md = (skill_dir / "references" / "upstream.md").read_text(encoding="utf-8")
                self.assertIn(spec["repo"], upstream_md)
                self.assertIn(spec["commit"], upstream_md)

                evals_json = json.loads((skill_dir / "evals" / "evals.json").read_text(encoding="utf-8"))
                self.assertEqual(evals_json["skill_name"], spec["name"])
                self.assertGreaterEqual(len(evals_json["evals"]), 3)
                for ev in evals_json["evals"]:
                    self.assertTrue(ev["id"])
                    self.assertTrue(ev["prompt"])
                    self.assertTrue(ev["expected_outcome"])
                    self.assertGreaterEqual(len(ev["assertions"]), 2)

                preflight_py = skill_dir / "scripts" / "preflight.py"
                self.assertEqual(preflight_py.read_bytes(), ref_bytes)
                proc = subprocess.run(
                    [sys.executable, "-B", str(preflight_py), "--json"],
                    cwd=str(skill_dir),
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                payload = json.loads(proc.stdout)
                self.assertEqual(payload["skill"], spec["name"])
                self.assertEqual(payload["status"], "ok")

    def test_synthetic_repo_match_and_mismatch_all_three(self):
        tmp_base = "/private/tmp" if Path("/private/tmp").is_dir() else tempfile.gettempdir()
        for spec in NEW_SKILLS:
            with self.subTest(skill=spec["name"]):
                preflight_py = SKILLS_ROOT / spec["name"] / "scripts" / "preflight.py"
                manifest = json.loads((SKILLS_ROOT / spec["name"] / "references" / "source.json").read_text(encoding="utf-8"))
                files = manifest["files"]
                repo_dir = Path(tempfile.mkdtemp(prefix=f"{spec['name']}-repo-", dir=tmp_base)).resolve()
                skill_parent = Path(tempfile.mkdtemp(prefix=f"{spec['name']}-skill-", dir=tmp_base)).resolve()
                skill_copy = skill_parent / spec["name"]
                try:
                    for item in files:
                        dest = repo_dir / item["path"]
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        dest.write_bytes(b"mismatch\n")
                    bad = subprocess.run(
                        [sys.executable, "-B", str(preflight_py), "--repo", str(repo_dir), "--json"],
                        cwd=str(SKILLS_ROOT / spec["name"]),
                        capture_output=True,
                        text=True,
                    )
                    self.assertEqual(bad.returncode, 1)
                    self.assertEqual(json.loads(bad.stdout)["status"], "blocked")

                    for sub in ("scripts", "references"):
                        (skill_copy / sub).mkdir(parents=True, exist_ok=True)
                    shutil.copy2(preflight_py, skill_copy / "scripts" / "preflight.py")
                    synthetic_files = []
                    for item in files:
                        raw = f"synthetic-{spec['name']}-{item['path']}\n".encode("utf-8")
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
                    ok = subprocess.run(
                        [sys.executable, "-B", str(skill_copy / "scripts" / "preflight.py"), "--repo", str(repo_dir), "--json"],
                        cwd=str(skill_copy),
                        capture_output=True,
                        text=True,
                    )
                    self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
                    ok_payload = json.loads(ok.stdout)
                    self.assertEqual(ok_payload["status"], "ok")
                    self.assertTrue(ok_payload["source_checked"])
                    file_checks = [c for c in ok_payload["checks"] if c["name"].startswith("file:")]
                    self.assertEqual(len(file_checks), len(files))
                    self.assertTrue(all(c["status"] == "match" for c in file_checks))
                finally:
                    shutil.rmtree(repo_dir, ignore_errors=True)
                    shutil.rmtree(skill_parent, ignore_errors=True)

    def test_reference_enrichments_and_pointers(self):
        for ref_path, repos in ENRICHMENT_FILES:
            self.assertTrue(ref_path.is_file(), f"Missing enrichment reference: {ref_path}")
            text = ref_path.read_text(encoding="utf-8")
            self.assertIn("MIT", text)
            for url, sha in repos:
                self.assertIn(url, text)
                self.assertIn(sha, text)

        for skill_md, pointer in SKILL_REFERENCE_POINTERS:
            text = skill_md.read_text(encoding="utf-8")
            self.assertIn(pointer, text)

    def test_attribution_and_setup_docs(self):
        attribution = (ROOT / "docs" / "attribution.md").read_text(encoding="utf-8")
        setup_doc = (ROOT / "setup-all-skills-prompt.md").read_text(encoding="utf-8")
        on_demand_doc = (ROOT / "docs" / "on-demand-runtimes.md").read_text(encoding="utf-8")

        self.assertIn("## Programmatic animation and video operators", attribution)
        self.assertIn("### Programmatic Animation & Video Operators (On-Demand)", setup_doc)
        self.assertIn("### Programmatic Animation & Video Operators (On-Demand)", on_demand_doc)
        for spec in NEW_SKILLS:
            self.assertIn(f"`{spec['name']}`", attribution)
            self.assertIn(f"https://github.com/{spec['repo']}/tree/{spec['commit']}", attribution)
            self.assertIn(f"[`{spec['name']}`]", setup_doc)
            self.assertIn(f"[`{spec['name']}`]", on_demand_doc)


if __name__ == "__main__":
    unittest.main()
