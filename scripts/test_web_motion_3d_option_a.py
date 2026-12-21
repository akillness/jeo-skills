#!/usr/bin/env python3
"""Offline contract checks for web-motion-3d-operators (react-three-fiber, pixijs, theatre-js) and enriched references."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = REPO_ROOT / ".agent-skills"
NEW_SKILLS = {
    "react-three-fiber": {
        "repo": "pmndrs/react-three-fiber",
        "commit": "d23a8b4b6415ba8df3516a37d379c076c5343e28",
        "license": "MIT",
        "sample_pkg": {"dependencies": {"react": "^18.3.1", "three": "^0.170.0", "@react-three/fiber": "^8.17.10"}},
        "expected_dep": "dep:@react-three/fiber",
    },
    "pixijs": {
        "repo": "pixijs/pixijs",
        "commit": "faa85b9db4656c4cfcca7ad21a2d0049b18ff85b",
        "license": "MIT",
        "sample_pkg": {"dependencies": {"pixi.js": "^8.24.0"}},
        "expected_dep": "dep:pixi.js",
    },
    "theatre-js": {
        "repo": "theatre-js/theatre",
        "commit": "6ea82b938ea49609489f6377ded693ccc6ee8f5b",
        "license": "Apache-2.0 AND AGPL-3.0-only",
        "sample_pkg": {
            "dependencies": {"@theatre/core": "^0.7.0"},
            "devDependencies": {"@theatre/studio": "^0.7.0"},
        },
        "expected_dep": "dep:@theatre/core",
    },
}


class WebMotion3DOptionATests(unittest.TestCase):
    def test_manifest_bundle_and_relationships(self) -> None:
        manifest = json.loads((SKILLS_ROOT / "skills.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["skill_count"], len(manifest["skills"]))
        by_name = {s["name"]: s for s in manifest["skills"]}
        for skill in NEW_SKILLS:
            self.assertIn(skill, by_name)
        self.assertEqual(manifest["bundles"]["web-motion-3d-operators"], list(NEW_SKILLS.keys()))
        self.assertEqual(
            manifest["relationship_groups"]["web-2d-3d-renderers"]["members"],
            ["threejs-fundamentals", "react-three-fiber", "pixijs"],
        )
        self.assertEqual(
            manifest["relationship_groups"]["web-motion-3d-choreography"]["members"],
            ["theatre-js", "react-three-fiber", "motion-primitives"],
        )

    def test_new_skills_structure_toon_and_source_pins(self) -> None:
        for name, cfg in NEW_SKILLS.items():
            sdir = SKILLS_ROOT / name
            for rel in ("SKILL.md", "SKILL.toon", "references/upstream.md", "references/source.json", "evals/evals.json", "scripts/preflight.py"):
                self.assertTrue((sdir / rel).is_file(), f"Missing {name}/{rel}")
            toon_bytes = (sdir / "SKILL.toon").read_bytes()
            self.assertLessEqual(len(toon_bytes), 1536, f"{name}/SKILL.toon exceeds 1536B")
            src = json.loads((sdir / "references" / "source.json").read_text(encoding="utf-8"))
            self.assertEqual(src["repository"], cfg["repo"])
            self.assertEqual(src["commit"], cfg["commit"])
            self.assertEqual(src["license"], cfg["license"])
            evals = json.loads((sdir / "evals" / "evals.json").read_text(encoding="utf-8"))
            self.assertGreaterEqual(len(evals["evals"]), 4)

    def test_theatre_license_split_documented(self) -> None:
        src = json.loads((SKILLS_ROOT / "theatre-js" / "references" / "source.json").read_text(encoding="utf-8"))
        self.assertEqual(src["license_notes"]["@theatre/core"], "Apache-2.0")
        self.assertEqual(src["license_notes"]["@theatre/studio"], "AGPL-3.0-only")
        self.assertEqual(src["license_notes"]["@theatre/r3f"], "Apache-2.0")
        body = (SKILLS_ROOT / "theatre-js" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("AGPL-3.0-only", body)
        self.assertIn("Apache-2.0", body)

    def test_preflight_json_and_project_inspection(self) -> None:
        for name, cfg in NEW_SKILLS.items():
            script = SKILLS_ROOT / name / "scripts" / "preflight.py"
            proc = subprocess.run([sys.executable, "-B", str(script), "--json"], capture_output=True, text=True, check=False)
            self.assertEqual(proc.returncode, 0, f"{name} preflight failed: {proc.stdout} {proc.stderr}")
            data = json.loads(proc.stdout)
            self.assertEqual(data["skill"], name)
            self.assertEqual(data["status"], "ok")
            self.assertFalse(data["runtime_verified"])
            with tempfile.TemporaryDirectory() as tmp:
                pkg = Path(tmp) / "package.json"
                pkg.write_text(json.dumps(cfg["sample_pkg"]), encoding="utf-8")
                proj_proc = subprocess.run(
                    [sys.executable, "-B", str(script), "--json", "--project", str(Path(tmp).resolve())],
                    capture_output=True, text=True, check=False,
                )
                self.assertEqual(proj_proc.returncode, 0, proj_proc.stdout)
                proj_data = json.loads(proj_proc.stdout)
                self.assertTrue(proj_data["project_checked"])
                checks = {c["name"]: c for c in proj_data["checks"]}
                self.assertEqual(checks[cfg["expected_dep"]]["status"], "declared")

    def test_enriched_references_and_license_guardrails(self) -> None:
        anim_ref = (SKILLS_ROOT / "motion-primitives" / "references" / "web-animation-libraries.md").read_text(encoding="utf-8")
        for token in (
            "barbajs/barba",
            "mattboldt/typed.js",
            "GPL-3.0-or-later",
            "michalsnik/aos",
            "nolimits4web/swiper",
            "greensock/GSAP",
            "Standard 'no charge' license",
            "darkroomengineering/lenis",
            "liabru/matter-js",
        ):
            self.assertIn(token, anim_ref)
        creative_ref = (SKILLS_ROOT / "threejs-fundamentals" / "references" / "creative-coding-2d-libraries.md").read_text(encoding="utf-8")
        for token in ("paperjs/paper.js", "processing/p5.js", "LGPL-2.1", "pixijs", "react-three-fiber"):
            self.assertIn(token, creative_ref)
        three_skill = (SKILLS_ROOT / "threejs-fundamentals" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("references/creative-coding-2d-libraries.md", three_skill)


if __name__ == "__main__":
    unittest.main()
